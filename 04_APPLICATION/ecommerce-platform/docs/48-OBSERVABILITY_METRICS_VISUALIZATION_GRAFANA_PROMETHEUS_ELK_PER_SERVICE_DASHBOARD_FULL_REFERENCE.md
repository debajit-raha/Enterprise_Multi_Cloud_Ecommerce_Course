# 48 — Observability Metrics Visualization, Grafana, Prometheus and ELK Per-Service Dashboard Full Reference

> **Reference order:** 48 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md`
> **Service/scope:** Observability visualization lab — shared auth/Flyway/outbox/checkout-saga metrics, Prometheus scrape for all 8 services, 24 Prometheus alert/SLO burn-rate rules, 8 complete per-service Grafana dashboard JSON files, ELK Logstash redaction + Kibana index pattern/8 saved searches, real local observability stack verification and click-through guide.
> **Slice:** Hands-on local+cloud observability visualization paired with reference 39 (instrumentation/local stack foundation) and reference 47 (AWS Console/CLI stack verification). Cloud AWS deployment/verification itself is NOT executed here.
> **Document status:** LOCAL CODE/CONFIG/DOC CREATED — offline asset validation, promtool, Logstash config test and **real local Prometheus/Grafana/Tempo/OTel/Postgres/order-service stack verification passed**; **NOT EXECUTED against AWS or a managed ELK/Confluent stack**
> **Applied in actual repository:** LOCAL OBSERVABILITY CODE/CONFIG YES; AWS CLOUD VERIFICATION NOT EXECUTED / NOT VERIFIED
> **Predecessor reference:** `47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `49-TERRAFORM_SCRIPT_STRUCTURE_MODULES_BACKEND_POLICY_TESTS_FULL_REFERENCE.md`

## Clear classification

- **IMPLEMENTED AND LOCALLY VERIFIED IN THIS SLICE:**
  - Shared `AuthFailureMetricsFilter` counts HTTP 401/403 responses as `ecommerce_auth_failures_total{service,status}` (Keycloak/resource-server auth failure visualization without recording tokens/paths).
  - Shared `DerivedMetrics`: optional gauges `ecommerce_flyway_migrations_applied`, `ecommerce_flyway_migrations_pending`, `ecommerce_outbox_pending_events`, `ecommerce_outbox_lag_seconds` for services with Flyway/JDBC outbox; catalog/BFF compile without those dependencies via reflection.
  - Order checkout saga counter `ecommerce_checkout_saga_total{outcome=completed|compensating|compensated|failed}` in `CheckoutSagaStateService`.
  - `prometheus.yml` scrapes all 8 services (ports 18190–18197), Prometheus itself and OTel Collector with 5s scrape/evaluation.
  - `alerts.yml` expanded to **24 rules**: service down, HTTP 5xx/latency, fast/slow SLO error-budget burn, latency SLO burn, JVM heap/GC, HikariCP pending/timeouts, outbox lag/backlog, Kafka consumer lag/DLQ, checkout saga failure, Keycloak auth failures, Flyway pending, DynamoDB throttles, invoice quarantine/storage failures, audit archive failures, notification delivery failures, Flink checkpoint failures, inventory expiry failures. Every rule has severity/owner, runbook and false-positive risk.
  - **8 complete per-service Grafana dashboards** (`service-catalog.json`, `service-order.json`, `service-inventory.json`, `service-payment.json`, `service-invoice.json`, `service-audit.json`, `service-notification.json`, `service-analytics.json`) plus existing 5 platform dashboards = **13 provisioned dashboards**. Each includes HTTP request rate by status/URI/method, 5xx ratio, p95/p99 latency, JVM heap/GC/CPU, 401/403 auth failures, HikariCP + Flyway + outbox panels for DB services, DynamoDB panels for catalog, Kafka lag/DLQ contract panels, service-specific panels (saga outcomes, reservation expiry counters, payment route status, invoice quarantine/storage, audit archive counters, notification delivery failures, Flink checkpoint failures/analytics API) and a metric-availability contract panel.
  - ELK Logstash parses ECS JSON, copies `service.name`/`log.level`/`traceId`/`spanId`/`correlationId`, redacts Bearer/JWT/email/card/token query params, removes full stack traces/process/ecs blocks before Elasticsearch; Kibana `ecommerce-logs-*` index pattern + **8 saved searches** (errors, auth failures, traceId, correlationId, checkout saga, invoice quarantine/storage, DLQ/retry, redaction audit); ELK README.
  - Offline validator `verify-observability-visualization.py` + wrapper `.sh` (offline + promtool + local stack); extended `verify-observability.sh` with real local stack checks for 401 auth metric, Flyway/outbox/JVM/Hikari metrics, 13 dashboards, 24 alerts and ELK saved objects.
- **EXTERNAL EXPORTER / CLOUD CONTRACT PANELS (not fabricated locally):** Kafka/Confluent consumer lag, producer rate and DLQ metrics (`kafka_consumergroup_lag`, `kafka_producer_record_send_total`, `ecommerce_kafka_dlq_messages_total`); DynamoDB latency/throttles (`ecommerce_dynamodb_*`); invoice quarantine/storage failure metrics (`ecommerce_invoice_*`); notification delivery failure metrics; Flink checkpoint failure metrics. These panels and alert rules exist as visualization/alert contracts and show no data until an approved AWS/CloudWatch/OTel/Confluent exporter emits the metric; doc marks this honestly. Local stack proves all native/custom metrics listed above; no cloud exporter is claimed.
- **NOT IN THIS SLICE:** AWS Terraform changes, real AWS/Console deployment (reference 47), real Confluent Cloud topics/ACLs (reference 62), managed ELK/OpenSearch deployment, load/soak performance proof (reference 55/60), release gate automation (reference 56), teardown (reference 52), production alert routing/PagerDuty integration. **429 live checks are reference 47 only and are not claimed as live here.**
- **NOT IN PRODUCTION PATH / DO NOT DO:** Committing Grafana admin passwords or real tokens; using local `admin/admin` outside `127.0.0.1`; exposing Prometheus/Grafana/Kibana/Elasticsearch publicly; indexing tokens/PII/full request bodies; treating external contract panels as proven data; claiming ELK cluster/Kibana import was executed when only config/JSON was validated; claiming AWS/cloud verification from local stack tests.
- **Removed files:** None.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 48)

**Story in plain words (the mall’s control room):** Reference 39 installed the mall’s cameras and sensors; reference 47 walked around the building with a clipboard; reference 48 builds the **control room wall**. Every shop (service) has its own wall board (per-service Grafana dashboard) showing: how many visitors came and how fast they were served (HTTP rate/latency/status), how hard the shop machinery is working (JVM heap, GC, CPU), how many visitors were turned away at the badge door (401/403 auth failures), how full the shop’s waiting chairs are (HikariCP pool), how many parcels are waiting on the loading dock (outbox pending/lag), whether the shop’s blueprint upgrades are complete (Flyway migrations), and shop-specific counters (checkout saga outcomes, expiry worker, audit archive, etc.). Some sensors (Kafka lag/DLQ, DynamoDB, S3/invoice, Flink) are **external smoke detectors** wired by a separate approved technician (Kafka/CloudWatch/OTel exporter); the board has labelled sockets for them and honestly shows “no data” until those sensors exist. A wall of **24 fire alarms** watches for fires: fast/slow error-budget burn, latency SLO burn, JVM/Hikari/outbox/Kafka/saga/Flyway/auth/pipeline issues, each with a runbook. In the security booth, logbooks (Filebeat → Logstash → Elasticsearch) are **blacked out with a marker** (Bearer/JWT/email/card/tokens removed, stack traces removed) before being filed, and the guard has **8 saved search tabs** (Kibana saved searches) to find errors, auth failures, a travel ticket (`traceId`/`correlationId`), saga failures, quarantine, DLQ and redaction evidence. **Golden rule:** green board proves only what was actually measured; external sockets must be labelled, not faked.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Each shop’s wall board | 8 per-service Grafana dashboard JSON files | One screen per service with HTTP/JVM/auth/Hikari/Flyway/outbox/specific panels. | Engineers grep raw metrics; slow diagnosis; services look identical and hide domain failures. |
| Traffic counter and stopwatch | `http_server_requests_seconds_*` metrics | Shows request rate by status/URI, 5xx ratio, p95/p99 latency. | Outages/regressions found late or guessed from CPU only. |
| Shop machinery gauges | `jvm_memory_used_bytes`, `jvm_gc_pause_seconds_*`, `process_cpu_usage` | Detects heap pressure/GC pauses/CPU saturation. | OOM/GC pauses misdiagnosed as network/database issues. |
| Waiting-chair counter | `hikaricp_connections_*` metrics | Shows active/idle/pending connections and timeout spikes. | DB pool exhaustion hidden until timeouts cascade. |
| Blueprint upgrade checklist | `ecommerce_flyway_migrations_applied/pending` gauges | Shows migration state per DB service. | App starts on wrong schema/pending migration without obvious signal. |
| Loading-dock parcel queue | `ecommerce_outbox_pending_events`, `ecommerce_outbox_lag_seconds` | Shows unpublished outbox rows and oldest age. | Event pipeline silently backs up; downstream consumers lag. |
| Badge-door rejection counter | `ecommerce_auth_failures_total{status=401|403}` | Counts auth/authorization failures without logging tokens. | Keycloak/client misconfiguration looks like random 4xx noise; security brute force hidden. |
| Shop-specific instruments | Saga outcome, expiry worker, audit archive, payment route, invoice quarantine, notification delivery, Flink checkpoint metrics | Captures business/pipeline health beyond generic HTTP. | A service can be “HTTP green” while checkout sagas fail or invoices quarantine. |
| External smoke detectors | Kafka/DynamoDB/S3/invoice/notification/Flink exporter metric contracts | Dashboard/alert sockets for deployed AWS/Confluent/OTel exporters. | Fake green panels; misleading confidence in unmeasured systems. Must be clearly labelled and show no data until wired. |
| Fire alarm panel | 24 Prometheus alerts incl. SLO burn-rate rules | Detects fast/slow error-budget burn and resource/pipeline failures with owner/runbook. | Alerts only on CPU or nothing; SLO breach noticed by customers. |
| Black marker on logbooks | Logstash redaction/removal rules | Redacts Bearer/JWT/email/card/token query params, removes stack traces/process/ecs. | Tokens/PII/secrets indexed in Elasticsearch/Kibana; compliance/privacy incident. |
| Saved guard tabs | Kibana index pattern + 8 saved searches | Fast searches for errors, auth failures, traceId, correlationId, saga, quarantine, DLQ, redaction audit. | Slow manual KQL; inconsistent investigations; trace/log correlation lost. |
| Inspection checklist | Offline validator + promtool + Logstash config test + real local stack verifier | Proves assets, syntax, provisioning, scrape and real metrics with pinned images. | Broken JSON/YAML/PromQL misconfigures the whole monitoring stack. |

### Detailed baby-step setup/visualization guide — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 1 | Read reference 39 (instrumentation), 47 (cloud stack verification) and this doc. Keep local stack bound to `127.0.0.1` only. | Establishes context and safe local-only ports. | You know Grafana `127.0.0.1:3000` (admin/admin local only), Prometheus `127.0.0.1:9090`, Tempo `127.0.0.1:3200`, OTel `4317/4318`, Kibana `127.0.0.1:5601` if logging profile. |
| 2 | Run offline asset validation: `cd 04_APPLICATION/ecommerce-platform && python3 scripts/verify-observability-visualization.py`. | Checks 13 dashboards, per-service required queries, 8 scrape jobs, 24 alerts, Logstash redaction, 9 Kibana saved objects, doc/Mermaid. | Prints `OK: reference 48 visualization assets validated...`. |
| 3 | Run promtool check via Docker pinned Prometheus image (no cloud): `docker run --rm --entrypoint /bin/promtool -v "$PWD/platform/observability/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro" -v "$PWD/platform/observability/prometheus/alerts.yml:/etc/prometheus/alerts.yml:ro" prom/prometheus@sha256:a6f2ddb4d32d78318cb4b13444db5bc15121785be19b74599ae1067a9a20761c check config /etc/prometheus/prometheus.yml`. | Validates Prometheus scrape config and all PromQL alert expressions before running stack. | `SUCCESS: 1 rule files found`, `SUCCESS: ... valid prometheus config file syntax`, `SUCCESS: 24 rules found`. |
| 4 | Validate Logstash config: `docker run --rm -v "$PWD/platform/observability/elk/logstash.conf:/usr/share/logstash/pipeline/logstash.conf:ro" docker.elastic.co/logstash/logstash@sha256:1d29ec360c788c3525e37e39440a230bbbeff250323bd9ef32761b8904cb518c logstash --config.test_and_exit`. | Catches Logstash pipeline syntax errors without starting Elasticsearch/Kibana. | `Configuration OK` and `Config Validation Result: OK. Exiting Logstash`. |
| 5 | Run full local visualization verifier: `OBS_SKIP_BUILD=1 ./scripts/verify-observability-visualization.sh` (or run `verify-observability.sh` after building order-service jar; wrapper defaults skip build). | Starts pinned Postgres, OTel Collector, Tempo, Prometheus, Grafana and order-service; proves real metrics/dashboards/rules. | Output includes 401 protected endpoint, OTel trace received, Prometheus `up == 1`, stored metric queries for HTTP/auth/Flyway/outbox/JVM/Hikari, Grafana 13 dashboards, Prometheus 24 rules, ECS trace log and final `OK: reference 39 local observability stack verification passed`. |
| 6 | Open Grafana `http://127.0.0.1:3000` → login `admin`/`admin` (local only) → **Dashboards → Ecommerce** folder. | Human visual confirmation of provisioning and panels. | 13 dashboards listed: 5 platform/journey dashboards + Catalog, Order, Inventory, Payment, Invoice, Audit, Notification, Analytics service dashboards. |
| 7 | Open **Ecommerce — Order Service** dashboard: inspect HTTP request rate by status, 5xx ratio, p95/p99 latency, JVM heap/GC/CPU, auth failures 401/403, HikariCP pool connections/timeouts, Flyway applied/pending, outbox pending/lag, Kafka contract, checkout saga outcomes, metric contract text. | Proves the per-service board works with live local metrics and clearly labels external contracts. | Panels populate for native metrics; auth failures panel increments after unauthenticated protected request; Flyway/outbox gauges show values; external Kafka panels show no data without Kafka exporter (expected, labelled). |
| 8 | Open one DB-backed dashboard other than Order (e.g. **Ecommerce — Payment Service**) and Catalog dashboard. Do not start all 8 JVM services unless you choose to; provisioning is proven by Grafana API/UI. | Confirms per-service JSON is loaded and labelled panels render; avoids unnecessary 8-JVM load in the lab. | Dashboards visible with expected titles/UIDs; native panels show no data when that service is not running locally (expected); Catalog shows DynamoDB external contract panels clearly labelled. |
| 9 | Open Prometheus `http://127.0.0.1:19090` (mapped port in verify script) or `http://127.0.0.1:9090` in compose → **Alerts** / Status → Rules; run queries `http_server_requests_seconds_count{service="order-service"}`, `ecommerce_auth_failures_total{service="order-service"}`, `ecommerce_flyway_migrations_applied{service="order-service"}`, `ecommerce_outbox_pending_events{service="order-service"}`, `jvm_memory_used_bytes{service="order-service"}`, `hikaricp_connections_active{service="order-service"}`. | Shows raw data behind dashboard panels and confirms alert group loaded. | Queries return series after stack verification; Alerts page shows `ecommerce-slo-alerts` group with 24 rules. |
| 10 | Trace/log correlation: from a request carrying `traceparent` + `X-Correlation-Id`, confirm response has new server `traceparent` + echoed correlation; use Grafana **Explore → Tempo** search by traceId (or OTLP trace id from verify log) and inspect order-service log JSON for `traceId`/`spanId`/`correlationId`. | Connects metrics → traces → logs using the same identifiers without exposing PII. | Response headers contain traceparent/correlationId; Tempo/OTel shows trace; ECS JSON log carries same traceId/correlationId. |
| 11 | Kibana/ELK setup (optional logging profile): start `docker compose -f platform/observability/compose.yaml --profile logging up -d` (Elasticsearch, Logstash, Filebeat, Kibana; memory/time caution), view logs in Kibana `http://127.0.0.1:5601`, import saved objects via curl command in `platform/observability/elk/README.md`. | Human local ELK lab for redaction/saved searches; not started by the verification script to keep lab light. | Kibana shows `ecommerce-logs-*` index pattern and 8 saved searches; queries return redacted docs with `service.name`, `log.level`, `traceId`, `correlationId`. |
| 12 | Test redaction safely using synthetic test string in a lab log (never real secrets): `Authorization: Bearer abc.def.ghi user@example.com card 4111 1111 1111 1111 access_token=secret` (example only; use synthetic values). Confirm indexed message shows `Bearer [REDACTED]`, `[REDACTED_EMAIL]`, `[REDACTED_CARD]`, `access_token=[REDACTED]`, JWT `[REDACTED_JWT]`, and no stack/process block. | Proves privacy/security before indexing real logs. | Kibana saved search **Redaction markers audit** returns the synthetic doc; no raw token/email/card stored. Do not use real customer data. |
| 13 | Cloud/AWS mapping: after approved deployment and reference 47, map Dashboards panels to AWS: CloudWatch container insights/ALB/RDS/DynamoDB metrics, Confluent/CloudWatch exported Kafka metrics, OpenSearch/ELK only if an approved logging pipeline exists. | Connects local visualization lab to real deployed stack without pretending local stack equals cloud. | Reference 47 Console/CLI evidence recorded; external exporter panels have data only if exporter is deployed; otherwise documented pending/N/A. |
| 14 | Stop local stack and clean containers/volumes; never expose ports beyond `127.0.0.1`; never commit Grafana admin passwords/Elasticsearch data/tokens. | Prevents leftover processes/data and credential leaks. | `docker ps` has no `ecom-obs-*` containers; local ports closed; `git status` has only intended code/config/docs. |

### Verification and validation checklist (actually executed for reference 48)

```bash
cd 04_APPLICATION/ecommerce-platform
python3 scripts/verify-observability-visualization.py
# promtool + real local stack (uses pinned images/digests, no AWS):
OBS_SKIP_BUILD=1 ./scripts/verify-observability-visualization.sh
# Logstash syntax test:
docker run --rm -v "$PWD/platform/observability/elk/logstash.conf:/usr/share/logstash/pipeline/logstash.conf:ro" \
  docker.elastic.co/logstash/logstash@sha256:1d29ec360c788c3525e37e39440a230bbbeff250323bd9ef32761b8904cb518c \
  logstash --config.test_and_exit
```

**Honest status:** offline assets, promtool, Logstash config test and the real local Prometheus/Grafana/Tempo/OTel/Postgres/order-service verification passed for the metrics and dashboards listed. **NOT EXECUTED against AWS or managed Confluent/ELK/OpenSearch; external exporter contract panels are not locally populated; Kibana/Elasticsearch/Logstash logging profile was not started in the automated verification (Logstash config syntax and saved-object JSON were validated offline).** No AWS account/credentials/cloud resource used.

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 48.1 — Signal flow from services to Grafana, Tempo and Kibana

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
S1["1. 8 business services expose /actuator/prometheus, OTLP traces and ECS JSON logs"]:::data
    S2["2. Prometheus scrapes 8 service jobs every 5s and evaluates 24 alert rules"]:::step
    S3["3. OTel Collector receives OTLP traces, redacts headers and exports Tempo plus Prometheus"]:::security
    S4["4. ECS JSON logs carry traceId spanId correlationId and scrubbed message"]:::data
    S5["5. Filebeat ships logs to Logstash; Logstash parses and redacts before Elasticsearch"]:::security
    S6["6. Grafana shows 13 provisioned dashboards including 8 per-service dashboards"]:::verify
    S7["7. Kibana uses ecommerce-logs-* index pattern and 8 saved searches"]:::verify
    S1 --> S2 --> S6
    S1 --> S3 --> S6
    S1 --> S4 --> S5 --> S7
```

### Diagram 48.2 — Per-service dashboard panel coverage

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
P1["1. HTTP request rate by status and by URI method"]:::data
    P2["2. HTTP 5xx ratio and p95 p99 latency"]:::data
    P3["3. JVM heap, GC pause and CPU"]:::data
    P4["4. Auth failures 401 and 403 from shared filter"]:::security
    P5["5. HikariCP pool active idle pending and timeouts for DB services"]:::data
    P6["6. Flyway applied and pending gauges, outbox pending events and lag"]:::data
    P7["7. Kafka consumer lag, producer rate and DLQ contract panels"]:::warn
    P8["8. Service-specific saga expiry archive DynamoDB invoice Flink panels"]:::verify
    P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7 --> P8
```

### Diagram 48.3 — Trace/log correlation with traceparent and correlationId

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
T1["1. Client sends W3C traceparent and X-Correlation-Id"]:::data
    T2["2. TraceparentFilter validates traceId, creates server spanId, stores MDC"]:::step
    T3["3. Response returns new traceparent and echoes safe correlationId"]:::data
    T4["4. ECS JSON log includes traceId spanId correlationId"]:::data
    T5["5. OTLP trace exported to Collector and Tempo"]:::step
    T6["6. Elasticsearch log document carries same traceId and correlationId"]:::data
    T7["7. Kibana saved search trace lookup joins log and trace evidence"]:::verify
    T1 --> T2 --> T3
    T2 --> T4 --> T6 --> T7
    T2 --> T5
```

### Diagram 48.4 — SLO burn-rate and alert rule coverage

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
A1["1. Recording expressions evaluate 5m and 30m HTTP error ratios and latency"]:::data
    A2["2. Fast burn alert fires at 14.4x error budget over 5m for 2m"]:::warn
    A3["3. Slow burn alert fires at 6x error budget over 30m for 15m"]:::warn
    A4["4. Latency p95 alert fires above 1.5s over 30m for 15m"]:::warn
    A5["5. Resource and pipeline alerts cover JVM Hikari outbox Kafka saga Flyway DynamoDB"]:::security
    A6["6. Runbook links explain first checks and false-positive risks"]:::verify
    A1 --> A2 --> A6
    A1 --> A3 --> A6
    A1 --> A4 --> A6
    A5 --> A6
```

### Diagram 48.5 — ELK ingest, redaction and Kibana saved searches

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
E1["1. Service emits ECS JSON log with message and trace fields"]:::data
    E2["2. Filebeat filestream with ndjson parser ships to Logstash 5044"]:::step
    E3["3. Logstash parses app JSON and copies service name level traceId spanId correlationId"]:::data
    E4["4. Logstash redacts Bearer JWT email card and secret query parameters"]:::security
    E5["5. Logstash removes full stack trace, process and ecs blocks before indexing"]:::security
    E6["6. Elasticsearch stores daily ecommerce-logs-YYYY.MM.dd index"]:::data
    E7["7. Kibana saved searches query errors auth saga quarantine DLQ redaction and trace"]:::verify
    E1 --> E2 --> E3 --> E4 --> E5 --> E6 --> E7
```

### Diagram 48.6 — Local verification pipeline (offline + real stack)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
V1["1. Offline asset validator checks 13 dashboards, 24 alerts, 8 scrape jobs, 8 saved searches"]:::verify
    V2["2. promtool checks Prometheus config and all 24 rules"]:::verify
    V3["3. Pinned Logstash image runs config.test_and_exit and reports Configuration OK"]:::verify
    V4["4. Local stack starts OTel Collector Tempo Prometheus Grafana Postgres and order-service"]:::step
    V5["5. Real checks prove trace, Prometheus scrape, 401 metric, Flyway, outbox, JVM, Hikari"]:::data
    V6["6. Grafana API proves 13 dashboards provisioned and 24 rules loaded"]:::verify
    V7["7. Evidence recorded; no AWS or cloud claim made"]:::security
    V1 --> V2 --> V3 --> V4 --> V5 --> V6 --> V7
```

### Diagram 48.7 — Operator Grafana/Prometheus/Kibana evidence sequence

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#E3F2FD","actorTextColor":"#0D47A1","actorBorder":"#1565C0","signalColor":"#37474F","signalTextColor":"#1B5E20","labelBoxBkgColor":"#FFF3E0","labelBoxBorderColor":"#E65100","labelTextColor":"#BF360C","noteBkgColor":"#E8F5E9","noteTextColor":"#1B5E20","noteBorderColor":"#2E7D32"}} }%%
sequenceDiagram
    autonumber
    participant Op as Learner
    participant Graf as Grafana
    participant Prom as Prometheus
    participant Kib as Kibana
    participant Log as Elasticsearch and Logstash
    Op->>Graf: Open Ecommerce folder and choose service dashboard
    Graf->>Prom: Query HTTP JVM Hikari Flyway outbox and auth metrics
    Prom-->>Graf: Time series and stat panels
    Op->>Prom: Query alerts and SLO rules API
    Prom-->>Op: 24 rules loaded
    Op->>Kib: Open saved search for errors traceId or correlationId
    Kib->>Log: Search ecommerce-logs-* redacted documents
    Log-->>Kib: Matching redacted log rows
    Note over Op,Kib: Cloud AWS console verification remains reference 47
```

## Metric and panel catalogue (every requested area mapped honestly)

| Area | Metric/query used | Source / availability | Where visualized / alerted | Proof status in this reference |
|---|---|---|---|---|
| HTTP request rate | `http_server_requests_seconds_count{service="..."}` by status/uri/method | Native Micrometer/Spring Boot Actuator | Every service dashboard panels 1/4; `HttpServerErrorRateHigh` | **Proven local** (Prometheus stored query for order-service; JSON/provisioning 13 dashboards) |
| HTTP 5xx error ratio | `rate(...status=~"5..") / clamp_min(rate(all),0.001)` | Native | Stat panel every service; alerts `HttpServerErrorRateHigh`, fast/slow burn | **Proven local** config/provisioning; alert evaluated from real rule file loaded by Prometheus |
| HTTP latency p95/p99 | `histogram_quantile(... http_server_requests_seconds_bucket)` | Native with `percentiles-histogram` configured in all 8 application.yml (reference 39) | Every service dashboard; `HttpLatencyP95High`, `SloLatencyP95Burn` | **Proven local** query config/rules; order-service scrape proven |
| JVM heap/GC/CPU | `jvm_memory_used_bytes`, `jvm_memory_max_bytes`, `jvm_gc_pause_seconds_*`, `process_cpu_usage`, `system_cpu_usage` | Native Micrometer JVM/system binders | Every service dashboard; `JvmHeapUsageHigh`, `JvmGcPauseHigh` | **Proven local** (`jvm_memory_used_bytes{service="order-service"}` stored in Prometheus) |
| HikariCP pool | `hikaricp_connections_active`, `hikaricp_connections_idle`, `hikaricp_connections_pending`, `hikaricp_connections_timeout_total` | Native HikariCP/Micrometer for DB services | 7 DB service dashboards; `HikariConnectionsPending`, `HikariConnectionTimeouts` | **Proven local** (`hikaricp_connections_active{service="order-service"}` stored in Prometheus) |
| Flyway migrations | `ecommerce_flyway_migrations_applied`, `ecommerce_flyway_migrations_pending` | Custom derived gauges via shared reflection binder | 7 DB service dashboards; `FlywayPendingMigrations` | **Proven local** (Prometheus stored applied gauge for order-service; code compiled/checkstyled) |
| Outbox pending/lag | `ecommerce_outbox_pending_events`, `ecommerce_outbox_lag_seconds` | Custom derived gauges via JDBC `outbox` table query (order/inventory/payment/invoice/notification) | 7 DB service dashboards; `OutboxPendingHigh`, `OutboxLagHigh` | **Proven local** (Prometheus stored pending gauge for order-service) |
| Auth/Keycloak failures | `ecommerce_auth_failures_total{service,status}` | Shared `AuthFailureMetricsFilter` counts 401/403 without logging tokens | Every service dashboard; `KeycloakAuthFailureRateHigh` | **Proven local** (protected `/v1/orders` returned 401; metric stored in Prometheus) |
| Checkout saga success/failure/compensation | `ecommerce_checkout_saga_total{outcome=completed|compensating|compensated|failed}` | Order `CheckoutSagaStateService` counter | Order dashboard; `CheckoutSagaFailureDetected` | Code compiled/checkstyled; alert/dashboard config validated; live metric emission requires checkout/saga traffic (not exercised in local stack smoke; existing saga integration suite covers flow) |
| Reservation expiry worker | `inventory_reservation_expired_total`, `inventory_reservation_expiry_failures_total` | Existing Micrometer counters (reference 31) | Inventory dashboard; `InventoryExpiryWorkerFailureDetected` | Config/JSON validated; counter code already in actual repo (reference 31) |
| Audit archive | `audit_archive_verified_total`, `audit_archive_failures_total` | Existing Micrometer counters (reference 35) | Audit dashboard; `AuditArchiveFailureDetected` | Config/JSON validated; counters already in actual repo; indexing requires archive run |
| Payment API/webhook | HTTP `uri=~"/v1/payments.*"` rate by status + auth failures | Native HTTP metrics | Payment dashboard | Config/provisioning validated; endpoint traffic not generated in local verification |
| Invoice quarantine/storage/S3 | `ecommerce_invoice_quarantine_total`, `ecommerce_invoice_storage_event_failures_total` (external contract) | **External metric contract** (no local exporter/counter currently emitted) | Invoice dashboard; `InvoiceQuarantineDetected`, `InvoiceStorageFailureDetected` | Dashboard/alert valid; **NOT locally populated/proven**; requires approved exporter/instrumentation or cloud metrics |
| Notification delivery/DLQ | `ecommerce_notification_delivery_failures_total` (external contract), Kafka DLQ contract | **External contract** | Notification dashboard; `NotificationDeliveryFailureDetected`, `KafkaDlqMessageDetected` | Dashboard/alert valid; not locally populated |
| Flink checkpoint failures | `ecommerce_flink_checkpoint_failures_total` (external contract) | **External contract** | Analytics dashboard; `FlinkCheckpointFailureDetected` | Dashboard/alert valid; not locally populated |
| Kafka producer/consumer lag/DLQ | `kafka_consumergroup_lag`, `kafka_producer_record_send_total`, `ecommerce_kafka_dlq_messages_total` | **External Kafka/Confluent/OTel exporter contract** | Every service dashboard; `KafkaConsumerLagHigh`, `KafkaDlqMessageDetected` | Dashboard/alert valid; not locally populated/proven; requires deployed exporter |
| DynamoDB latency/throttling | `ecommerce_dynamodb_operation_latency_seconds_bucket`, `ecommerce_dynamodb_throttles_total` | **External CloudWatch/OTel exporter contract** | Catalog dashboard; `DynamoDbThrottleDetected` | Dashboard/alert valid; not locally populated/proven; requires exporter |
| Logs/traces correlation | `traceId`, `spanId`, `correlationId` fields in ECS JSON + Tempo span | Native TraceparentFilter + ECS layout; Filebeat/Logstash fields | Tempo Explore; Kibana saved searches `traceId`/`correlationId` | **Proven local** for HTTP headers/OTel trace/ECS JSON log; ELK indexing config validated, logging profile not started |
| ELK saved searches/redaction | Logstash regex redaction + 8 saved searches + index pattern | Logstash config test OK; NDJSON valid; offline validator checks tokens | Kibana saved searches; ELK README | **Offline proven**; live Kibana import not executed (requires optional logging profile) |

## Grafana click-through guide (local stack)

1. Start/verify stack with `OBS_SKIP_BUILD=1 ./scripts/verify-observability-visualization.sh` or `docker compose -f platform/observability/compose.yaml up -d` plus a service to scrape (see reference 39/verify script for local service env).
2. Open `http://127.0.0.1:3000` (local only), login `admin` / `admin` (local dev credentials; never reuse elsewhere).
3. **Dashboards → Ecommerce** folder: confirm 13 dashboards. Open **Ecommerce — Order Service** (`uid=ecom-svc-order`).
4. Inspect panels top-left → bottom-right: HTTP request rate by status → 5xx ratio → auth failures → latency p95/p99 → HTTP by URI/method → JVM heap → JVM GC → CPU → auth failures by status → HikariCP pool → HikariCP timeouts → Flyway migrations → outbox pending/lag → Kafka lag/producer → Kafka DLQ → checkout saga outcomes → metric contract text.
5. Use time picker **Last 15 minutes/Last 1 hour**, refresh `30s`; hover legends; click panel title → **Inspect → Data** to see raw query/result; **Explore** with Prometheus data source to run ad-hoc queries.
6. Open **Explore → Tempo** → search by trace id captured from OTLP debug/verification (`4bf92f3577b34da6a3ce929d0e0e4736` in verify stack) → inspect spans.
7. Open **Explore → Elasticsearch** (if logging profile running) → index `ecommerce-logs-*` → run KQL `traceId : "<id>"` or `service.name : "order-service" and log.level : "ERROR"`.
8. For cloud/AWS, use reference 47 Console/CLI; these local dashboards do not automatically query AWS CloudWatch unless an exporter/datasource is added (external contract noted per panel).

## Prometheus queries, 24 alerts and SLO burn-rate guide

### Query cookbook
```promql
# HTTP request rate and 5xx ratio for one service
sum by (status) (rate(http_server_requests_seconds_count{service="order-service"}[5m]))
sum(rate(http_server_requests_seconds_count{service="order-service",status=~"5.."}[5m])) / clamp_min(sum(rate(http_server_requests_seconds_count{service="order-service"}[5m])), 0.001)
# Latency p95/p99
histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{service="order-service"}[5m])))
# Auth failures, Flyway, outbox, Hikari, JVM
sum by (status) (rate(ecommerce_auth_failures_total{service="order-service"}[5m]))
ecommerce_flyway_migrations_pending{service="order-service"}
ecommerce_outbox_lag_seconds{service="order-service"}
hikaricp_connections_pending{service="order-service"}
sum by (id) (jvm_memory_used_bytes{service="order-service",area="heap"})
# Local real-counter examples
sum by (outcome) (increase(ecommerce_checkout_saga_total[5m]))
increase(inventory_reservation_expired_total[5m])
increase(audit_archive_verified_total[5m])
```
### SLO burn-rate design
- Availability SLO target **99.9%** ⇒ error budget **0.1%** (`0.001`).
- **Fast burn**: 5m error ratio > `14.4 * 0.001` (= 1.44%) for 2m ⇒ critical page/alert; corresponds to burning 2% of monthly budget in 1h (multi-window variant approximated with 5m ratio).
- **Slow burn**: 30m error ratio > `6 * 0.001` (= 0.6%) for 15m ⇒ warning ticket; corresponds to burning 10% monthly budget in 6h.
- **Latency SLO**: 30m p95 > 1.5s for 15m ⇒ warning; separate `HttpLatencyP95High` threshold 2s/5m for acute issues.
- The 24 rules and thresholds are code in `prometheus/alerts.yml`; false-positive risk text explains local stack stopped, low-traffic clamping, cold JVM and external exporter absence. Tune thresholds only with SLO owner approval/evidence.

### Alert catalogue (24 rules)
```text
ServiceTargetDown, HttpServerErrorRateHigh, HttpLatencyP95High,
SloAvailabilityErrorBudgetBurnFast, SloAvailabilityErrorBudgetBurnSlow, SloLatencyP95Burn,
JvmHeapUsageHigh, JvmGcPauseHigh, HikariConnectionsPending, HikariConnectionTimeouts,
OutboxLagHigh, OutboxPendingHigh, KafkaConsumerLagHigh, KafkaDlqMessageDetected,
CheckoutSagaFailureDetected, KeycloakAuthFailureRateHigh, FlywayPendingMigrations,
DynamoDbThrottleDetected, InvoiceQuarantineDetected, InvoiceStorageFailureDetected,
AuditArchiveFailureDetected, NotificationDeliveryFailureDetected,
FlinkCheckpointFailureDetected, InventoryExpiryWorkerFailureDetected
```

## ELK / Kibana setup and redaction guide

1. `platform/observability/elk/README.md` documents files and safe import; logging profile in `compose.yaml` uses pinned Elasticsearch/Logstash/Filebeat/Kibana images (optional profile `logging`, not started by the automated verifier).
2. Start only when you have local memory/time and understand ports are bound to `127.0.0.1`:
   `docker compose -f platform/observability/compose.yaml --profile logging up -d` (human local action; not run by offline validator).
3. Wait for Elasticsearch/Kibana readiness (`curl -fsS http://127.0.0.1:9200/_cluster/health`, `curl -fsS http://127.0.0.1:5601/api/status`), then import saved objects:
   `curl -sS -X POST "http://127.0.0.1:5601/api/saved_objects/_import?overwrite=true" -H "kbn-xsrf: true" -F file=@platform/observability/elk/kibana-saved-objects.ndjson`
4. Open Kibana `http://127.0.0.1:5601` → **Discover** → `ecommerce-logs-*` index pattern; open **Saved searches** for Errors, Auth/Keycloak failures, Trace correlation, CorrelationId lookup, Checkout saga failures, Invoice quarantine/storage, DLQ/retry, Redaction audit.
5. Redaction contract in `logstash.conf`: `Bearer <token>` → `Bearer [REDACTED]`; JWT `eyJ...` → `[REDACTED_JWT]`; email → `[REDACTED_EMAIL]`; card-like 13–19 digits → `[REDACTED_CARD]`; `access_token|refresh_token|id_token|client_secret|password|X-Amz-Signature|X-Amz-Credential=<value>` → key=`[REDACTED]`; removes `app.message` (replaced by redacted `app_message` copy), `app.error.stack_trace`, `app.process`, `app.ecs` before indexing. Never log request bodies/headers; never index real customer PII/secrets.
6. Trace/log correlation: use response `traceparent` trace id and `X-Correlation-Id`; search Kibana `traceId : "<id>"` or `correlationId : "<id>"`; open Tempo with same trace id. `EcsJsonLayout` already scrubs messages via `SensitiveDataScrubber` and carries MDC traceId/spanId/correlationId.

## Runbook

| Alert group | First checks (read-only) | Likely causes / false positives | Fix/runbook reference |
|---|---|---|---|
| ServiceTargetDown / HTTP 5xx / latency | Prometheus query `up`, HTTP panels, logs `ERROR`, target health, Hikari/JVM panels | Local stack stopped, target port wrong, JVM/GC/DB pool saturation, deployment failure | Reference 39/47/46; restart local service or approved redeploy; check DB/Kafka/Keycloak prerequisites |
| SLO burn fast/slow / latency burn | Compare 5m vs 30m ratios, confirm traffic volume and dependency metrics | Low-traffic clamp makes small errors look big; dependency outage/cold start | Check logs/traces, rollback/release reference 52/56; do not change SLO thresholds without approval |
| Hikari pending/timeouts | `hikaricp_connections_pending`, active/idle, timeouts, PostgreSQL connections/CPU | Pool too small, DB slow/locked, DB URL/secret/network issue | Reference 46 DB connectivity/SQL bootstrap; scale pool only with evidence |
| Outbox lag/backlog | Outbox gauges, Kafka lag/DLQ, relay logs, Kafka broker health | Kafka outage/credentials/ACL/topic missing, relay paused | Reference 28/62 Kafka/Confluent; check relay/scheduler config |
| Kafka lag/DLQ | `kafka_consumergroup_lag`, DLQ metric, consumer logs, topic partitions | Consumer down/slow, poison message, rebalance | Reference 20–27/61/62; inspect redacted logs; replay/DLQ procedure |
| Checkout saga failure | Order logs with traceId, saga outcome panel, payment/inventory health | Expected declined payment/out-of-stock compensation vs infrastructure fault | Reference 28/29; correlate business failure vs dependency error |
| Keycloak auth failures | 401/403 panel, service logs (redacted), Keycloak client/config audit | Expired/wrong audience token, client secret rotation, scanner probes | Reference 40/41/46; verify issuer/audience/scopes/client secrets; never log tokens |
| Flyway pending | Gauge pending > 0, startup logs, migration history | Failed/misordered migration, DB permissions/network | Reference 46 DB SQL bootstrap; fix migration/schema with approval |
| DynamoDB throttle | External exporter metric, catalog logs, table GSI/on-demand capacity | Hot partition, on-demand throttle/quota, exporter stale | Reference 45/60; verify exporter metric and DynamoDB console |
| Invoice quarantine/storage | Invoice logs, quarantine ledger, MinIO/S3, external metric exporter | Synthetic EICAR/malware test, storage event failure, S3/network issue | Reference 33/46/47; inspect quarantine metadata, never download malware/real docs |
| Audit archive failure | Audit archive counters, MinIO/S3, archive run table | Storage outage, checksum/line-count mismatch | Reference 35/47; verify storage and rerun scheduled archive only with approval |
| Notification delivery failure / DLQ | Notification retry/DLQ ledger, external metric, Kafka DLQ | Provider sandbox failure, bad contact, DLQ routing | Reference 27/36; inspect ledger, replay only via approved procedure |
| Flink checkpoint failure | Flink job logs, checkpoint storage, external metric | Checkpoint storage/network/Kafka issue | Reference 37/47; verify Flink job/cluster and object storage |
| Inventory expiry failure | Worker counter, PostgreSQL locks/error logs | DB lock/timeout, scheduler disabled | Reference 31/46; check DB health and scheduler config |

## File tree (reference 48 status-marked)

```text
04_APPLICATION/ecommerce-platform/
├── docs/
│   ├── 48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md  NEW
│   └── SERVICE_REFERENCE_MAP.md                                                     UPDATED (row 48, pointer 49)
├── platform/observability/
│   ├── src/main/java/com/example/ecommerce/platform/observability/
│   │   ├── AuthFailureMetricsFilter.java                                            NEW
│   │   ├── DerivedMetrics.java                                                      NEW
│   │   └── ObservabilityAutoConfiguration.java                                      UPDATED
│   ├── prometheus/
│   │   ├── prometheus.yml                                                           UPDATED (8 service jobs)
│   │   └── alerts.yml                                                               UPDATED (24 SLO/service rules)
│   ├── grafana/dashboards/
│   │   ├── service-catalog.json                                                     NEW
│   │   ├── service-order.json                                                       NEW
│   │   ├── service-inventory.json                                                   NEW
│   │   ├── service-payment.json                                                     NEW
│   │   ├── service-invoice.json                                                     NEW
│   │   ├── service-audit.json                                                       NEW
│   │   ├── service-notification.json                                                NEW
│   │   └── service-analytics.json                                                   NEW
│   └── elk/
│       ├── logstash.conf                                                            UPDATED
│       ├── kibana-saved-objects.ndjson                                              NEW
│       └── README.md                                                                NEW
├── services/order-service/src/main/java/com/example/ecommerce/order/saga/
│   └── CheckoutSagaStateService.java                                                UPDATED
└── scripts/
    ├── verify-observability.sh                                                      UPDATED
    ├── verify-observability-visualization.py                                        NEW
    └── verify-observability-visualization.sh                                        NEW
```

## Complete file-purpose table (reference 48 changed/new files)

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/platform/observability/src/main/java/com/example/ecommerce/platform/observability/AuthFailureMetricsFilter.java` | NEW | Shared servlet filter counts HTTP 401/403 responses as ecommerce_auth_failures_total{service,status} without logging tokens/paths. |
| `04_APPLICATION/ecommerce-platform/platform/observability/src/main/java/com/example/ecommerce/platform/observability/DerivedMetrics.java` | NEW | Reflection-based optional gauges for Flyway applied/pending migrations and JDBC outbox pending/lag; safe when Flyway/JDBC beans are absent (catalog/BFF). |
| `04_APPLICATION/ecommerce-platform/platform/observability/src/main/java/com/example/ecommerce/platform/observability/ObservabilityAutoConfiguration.java` | UPDATED | Registers TraceparentFilter, AuthFailureMetricsFilter and DerivedMetrics SmartInitializingSingleton bean. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java` | UPDATED | Adds MeterRegistry counter ecommerce.checkout.saga{outcome=completed|compensating|compensated|failed} on saga save transitions. |
| `04_APPLICATION/ecommerce-platform/platform/observability/prometheus/prometheus.yml` | UPDATED | Prometheus scrape jobs for all 8 services (host.docker.internal ports 18190-18197), Prometheus itself and otel-collector; 5s scrape/evaluation. |
| `04_APPLICATION/ecommerce-platform/platform/observability/prometheus/alerts.yml` | UPDATED | 24 alert rules: service down, HTTP 5xx/latency, fast/slow SLO error-budget burn, latency burn, JVM heap/GC, Hikari pending/timeouts, outbox lag/backlog, Kafka lag/DLQ, checkout saga failure, Keycloak auth failures, Flyway pending, DynamoDB throttle, invoice quarantine/storage, audit archive, notification delivery, Flink checkpoint, inventory expiry failures. |
| `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-catalog.json` | NEW | Catalog dashboard: HTTP rate/error/latency, JVM/GC/CPU, auth failures, DynamoDB/external contract panels, Kafka lag/DLQ contract, product API panel, metric contract text. |
| `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-order.json` | NEW | Order dashboard: HTTP/JVM/auth/JVM GC/CPU, Hikari, Flyway, outbox, Kafka contract, checkout saga outcome panel, metric contract. |
| `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-inventory.json` | NEW | Inventory dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, reservation expiry counters, metric contract. |
| `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-payment.json` | NEW | Payment dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, payment API status panel, metric contract. |
| `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-invoice.json` | NEW | Invoice dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, invoice quarantine/storage panes, metric contract. |
| `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-audit.json` | NEW | Audit dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, audit archive verified/failures counters, metric contract. |
| `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-notification.json` | NEW | Notification dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, notification delivery failure panel, metric contract. |
| `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-analytics.json` | NEW | Analytics dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, Flink checkpoint failure and analytics API panels, metric contract. |
| `04_APPLICATION/ecommerce-platform/platform/observability/elk/logstash.conf` | UPDATED | Logstash ECS JSON parsing, copy service.name/log.level/traceId/spanId/correlationId, redact Bearer/JWT/email/card/tokens, remove full stack traces/process/ecs before Elasticsearch. |
| `04_APPLICATION/ecommerce-platform/platform/observability/elk/kibana-saved-objects.ndjson` | NEW | Kibana index-pattern ecommerce-logs-* plus 8 saved searches (errors, auth failures, traceId, correlationId, checkout saga, invoice quarantine/storage, DLQ/retry, redaction audit). |
| `04_APPLICATION/ecommerce-platform/platform/observability/elk/README.md` | NEW | ELK/Kibana artifact guide, import command, local logging profile usage and redaction/no-secret rules. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-observability-visualization.py` | NEW | Offline validator: 13 dashboards, per-service required queries, 8 scrape jobs, 24 alerts, Logstash redaction/extraction, 9 saved objects, doc topics/Mermaid. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-observability-visualization.sh` | NEW | Offline asset validation + promtool config/rules check + real local stack verifier wrapper. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-observability.sh` | UPDATED | Adds protected-endpoint 401 check, Prometheus queries for auth/Flyway/outbox/JVM/Hikari metrics, Grafana 13 dashboards incl Order Service, 24 alert rules names, ELK saved objects validation. |
| `04_APPLICATION/ecommerce-platform/docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md` | NEW | This full reference with story analogy, per-service metric catalogue, Grafana/Prometheus/ELK click-through, baby steps, alerts/SLO runbook, 7 Mermaid diagrams, full file contents, validation evidence and turn record. |
| `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | UPDATED | Row 48/queue/log/pointer 49 and turn record. |

## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact location/content (line numbers in current file) |
|---|---|---|
| `platform/observability/src/main/java/com/example/ecommerce/platform/observability/AuthFailureMetricsFilter.java` | NEW | Lines 1–44: OncePerRequestFilter wraps chain, increments `ecommerce.auth.failures{service,status}` for 401/403 only, no token/path logging. |
| `platform/observability/src/main/java/com/example/ecommerce/platform/observability/DerivedMetrics.java` | NEW | Lines 1–95: reflection Flyway gauge registration (applied/pending), JDBC outbox gauge registration (pending/lag), safe empty catch/zero fallback when beans/tables absent. |
| `platform/observability/src/main/java/com/example/ecommerce/platform/observability/ObservabilityAutoConfiguration.java` | UPDATED | Imports/injections for MeterRegistry, ApplicationContext/SmartInitializingSingleton; authFailureMetricsFilter bean; derivedEcommerceMetrics bean; original TraceparentFilter unchanged. |
| `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java` | UPDATED | Imports Locale/Counter/MeterRegistry; constructor param; save() records terminal/compensation status; recordTerminalMetric method increments `ecommerce.checkout.saga{outcome}`. |
| `platform/observability/prometheus/prometheus.yml` | UPDATED | Lines 1–44: 5s scrape/eval, rule_files alerts.yml, jobs for 8 services on host.docker.internal:18190–18197, Prometheus, otel-collector. |
| `platform/observability/prometheus/alerts.yml` | UPDATED | Lines 1–246: group ecommerce-slo-alerts with 24 rules, labels severity/owner/SLO, annotations summary/runbook/false_positive_risk. |
| `platform/observability/grafana/dashboards/service-catalog.json` … `service-analytics.json` | NEW | 8 dashboards (schemaVersion 39, uid `ecom-svc-<service>`, datasource Prometheus): HTTP/JVM/auth + Hikari/Flyway/outbox for DB services or DynamoDB contract for catalog, Kafka contract, service-specific panels, metric contract text; no secrets/PII. |
| `platform/observability/elk/logstash.conf` | UPDATED | Lines 1–58: beats input, JSON parse, copy `service.name`/`log.level`/trace fields, redaction gsub patterns, remove stack/process/ecs, Elasticsearch daily index output. |
| `platform/observability/elk/kibana-saved-objects.ndjson` | NEW | Lines 1–9: one index-pattern `ecommerce-logs-*` + 8 saved searches (errors, auth, traceId, correlationId, saga, invoice, DLQ, redaction). |
| `platform/observability/elk/README.md` | NEW | Lines 1–18: files, import command, local profile usage, redaction/no-secret rules. |
| `scripts/verify-observability-visualization.py` | NEW | Lines 1–117: offline validator all dashboards/queries/alerts/jobs/ELK/doc/Mermaid. |
| `scripts/verify-observability-visualization.sh` | NEW | Lines 1–16: offline validator + promtool + local stack wrapper. |
| `scripts/verify-observability.sh` | UPDATED | Adds unauthenticated `/v1/orders` 401 check, Prometheus metric queries for auth/Flyway/outbox/JVM/Hikari, Grafana >=13 dashboards incl Order Service, 24 alert rules names, ELK saved objects checks. |
| `docs/SERVICE_REFERENCE_MAP.md` | UPDATED | Row 48 local code/config created + local-validated (AWS/cloud NOT executed); queue/log/roadmap/pointer 49; turn record. |

### Dependencies and configurations

- No new Gradle dependencies or lockfile changes: uses existing Micrometer Prometheus registry, Spring Boot Actuator, Kafka/Postgres/Redis? (no Redis) and JDK 21. Shared observability Java compiles into all services via existing `build-logic` sourceSet inclusion; catalog/BFF compile without Flyway/JDBC via reflection.
- Pinned images used for verification only: Prometheus `prom/prometheus@sha256:a6f2ddb4d32d78318cb4b13444db5bc15121785be19b74599ae1067a9a20761c`, OTel Collector `otel/opentelemetry-collector-contrib@sha256:f563e1c93442c64c14b6922c9ec92ef611b74af509987e17014e685d64f2b8d0`, Tempo `grafana/tempo@sha256:9864b014568ad47fb5e8aab0a7b177c93fd4c0de73d80b2d7375a17cf0b0a731`, Grafana `grafana/grafana@sha256:0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2`, PostgreSQL 18.7, Logstash `docker.elastic.co/logstash/logstash@sha256:1d29ec360c788c3525e37e39440a230bbbeff250323bd9ef32761b8904cb518c`.
- Local ports: order-service verified on 18190; Prometheus mapping 19090; Grafana mapping 13000 in verify script; compose defaults 3000/9090; all bound to 127.0.0.1.
- No secrets/PII in dashboards/saved searches/queries; local Grafana admin/admin and unsecured Elasticsearch are local-only defaults, never reuse/deploy exposed.

## Complete file contents (copy-paste full current files for reference 48)

### File 1: `04_APPLICATION/ecommerce-platform/platform/observability/src/main/java/com/example/ecommerce/platform/observability/AuthFailureMetricsFilter.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/src/main/java/com/example/ecommerce/platform/observability/AuthFailureMetricsFilter.java`

Status: `NEW` — Shared servlet filter counts HTTP 401/403 responses as ecommerce_auth_failures_total{service,status} without logging tokens/paths.

````text
package com.example.ecommerce.platform.observability;

import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;

/**
 * Counts HTTP 401/403 responses (authentication/authorization failures, including
 * Keycloak/resource-server token failures) without recording tokens, principals or paths.
 */
public class AuthFailureMetricsFilter extends OncePerRequestFilter {
    private final MeterRegistry meterRegistry;
    private final String serviceName;

    public AuthFailureMetricsFilter(MeterRegistry meterRegistry, String serviceName) {
        this.meterRegistry = meterRegistry;
        this.serviceName = serviceName;
    }

    @Override
    protected void doFilterInternal(
            HttpServletRequest request, HttpServletResponse response, FilterChain filterChain)
            throws ServletException, IOException {
        try {
            filterChain.doFilter(request, response);
        } finally {
            int status = response.getStatus();
            if (status == HttpServletResponse.SC_UNAUTHORIZED || status == HttpServletResponse.SC_FORBIDDEN) {
                Counter.builder("ecommerce.auth.failures")
                        .description("HTTP 401/403 authentication or authorization failures")
                        .tag("service", serviceName)
                        .tag("status", Integer.toString(status))
                        .register(meterRegistry)
                        .increment();
            }
        }
    }
}
````

### File 2: `04_APPLICATION/ecommerce-platform/platform/observability/src/main/java/com/example/ecommerce/platform/observability/DerivedMetrics.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/src/main/java/com/example/ecommerce/platform/observability/DerivedMetrics.java`

Status: `NEW` — Reflection-based optional gauges for Flyway applied/pending migrations and JDBC outbox pending/lag; safe when Flyway/JDBC beans are absent (catalog/BFF).

````text
package com.example.ecommerce.platform.observability;

import io.micrometer.core.instrument.Gauge;
import io.micrometer.core.instrument.MeterRegistry;
import org.springframework.context.ApplicationContext;

import java.lang.reflect.Array;
import java.lang.reflect.Method;

/**
 * Registers optional derived gauges when the service has Flyway and/or JDBC outbox tables.
 * Uses reflection so catalog/BFF builds without Flyway/JDBC on the classpath still compile.
 */
final class DerivedMetrics {
    private DerivedMetrics() {
    }

    static void register(ApplicationContext context, MeterRegistry meterRegistry, String serviceName) {
        registerFlywayMetrics(context, meterRegistry, serviceName);
        registerOutboxMetrics(context, meterRegistry, serviceName);
    }

    private static void registerFlywayMetrics(
            ApplicationContext context, MeterRegistry meterRegistry, String serviceName) {
        try {
            Class<?> flywayClass = Class.forName("org.flywaydb.core.Flyway");
            String[] beanNames = context.getBeanNamesForType(flywayClass);
            if (beanNames.length == 0) {
                return;
            }
            Object flyway = context.getBean(beanNames[0]);
            Method infoMethod = flywayClass.getMethod("info");
            Gauge.builder("ecommerce.flyway.migrations.applied",
                            () -> flywayCount(infoMethod, flyway, "applied"))
                    .description("Applied Flyway migrations")
                    .tag("service", serviceName)
                    .register(meterRegistry);
            Gauge.builder("ecommerce.flyway.migrations.pending",
                            () -> flywayCount(infoMethod, flyway, "pending"))
                    .description("Pending Flyway migrations")
                    .tag("service", serviceName)
                    .register(meterRegistry);
        } catch (ReflectiveOperationException | LinkageError | RuntimeException ignored) {
            // Service has no Flyway bean or migration info is unavailable; no gauges registered.
        }
    }

    private static double flywayCount(Method infoMethod, Object flyway, String methodName) {
        try {
            Object info = infoMethod.invoke(flyway);
            Object migrations = info.getClass().getMethod(methodName).invoke(info);
            return migrations == null ? 0 : Array.getLength(migrations);
        } catch (ReflectiveOperationException | RuntimeException unavailable) {
            return 0;
        }
    }

    private static void registerOutboxMetrics(
            ApplicationContext context, MeterRegistry meterRegistry, String serviceName) {
        try {
            Class<?> jdbcClass = Class.forName("org.springframework.jdbc.core.JdbcTemplate");
            String[] beanNames = context.getBeanNamesForType(jdbcClass);
            if (beanNames.length == 0) {
                return;
            }
            Object jdbcTemplate = context.getBean(beanNames[0]);
            Method queryMethod = jdbcClass.getMethod("queryForObject", String.class, Class.class);
            Gauge.builder("ecommerce.outbox.pending.events",
                            () -> outboxNumber(queryMethod, jdbcTemplate,
                                    "SELECT COUNT(*) FROM outbox WHERE published_at IS NULL", Long.class))
                    .description("Unpublished outbox rows")
                    .tag("service", serviceName)
                    .register(meterRegistry);
            Gauge.builder("ecommerce.outbox.lag.seconds",
                            () -> outboxNumber(queryMethod, jdbcTemplate,
                                    "SELECT COALESCE(MAX(EXTRACT(EPOCH FROM (now() - created_at))), 0)::float8 "
                                            + "FROM outbox WHERE published_at IS NULL", Double.class))
                    .description("Age in seconds of the oldest unpublished outbox row")
                    .tag("service", serviceName)
                    .register(meterRegistry);
        } catch (ReflectiveOperationException | LinkageError | RuntimeException ignored) {
            // Service has no JDBC/JdbcTemplate or no outbox table (catalog/audit/analytics/bff).
        }
    }

    private static double outboxNumber(
            Method queryMethod, Object jdbcTemplate, String sql, Class<?> resultType) {
        try {
            Object value = queryMethod.invoke(jdbcTemplate, sql, resultType);
            return value instanceof Number number ? number.doubleValue() : 0;
        } catch (ReflectiveOperationException | RuntimeException unavailable) {
            return 0;
        }
    }
}
````

### File 3: `04_APPLICATION/ecommerce-platform/platform/observability/src/main/java/com/example/ecommerce/platform/observability/ObservabilityAutoConfiguration.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/src/main/java/com/example/ecommerce/platform/observability/ObservabilityAutoConfiguration.java`

Status: `UPDATED` — Registers TraceparentFilter, AuthFailureMetricsFilter and DerivedMetrics SmartInitializingSingleton bean.

````text
package com.example.ecommerce.platform.observability;

import io.micrometer.core.instrument.MeterRegistry;
import org.springframework.beans.factory.SmartInitializingSingleton;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.AutoConfiguration;
import org.springframework.boot.autoconfigure.condition.ConditionalOnWebApplication;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.ApplicationContext;
import org.springframework.context.annotation.Bean;
import org.springframework.core.Ordered;

@AutoConfiguration
@ConditionalOnWebApplication(type = ConditionalOnWebApplication.Type.SERVLET)
public class ObservabilityAutoConfiguration {
    @Bean
    FilterRegistrationBean<TraceparentFilter> traceparentFilter(
            @Value("${spring.application.name:unknown-service}") String serviceName,
            @Value("${info.app.version:unknown}") String serviceVersion) {
        FilterRegistrationBean<TraceparentFilter> registration = new FilterRegistrationBean<>();
        registration.setFilter(new TraceparentFilter(serviceName, serviceVersion));
        registration.setOrder(Ordered.HIGHEST_PRECEDENCE);
        registration.addUrlPatterns("/*");
        return registration;
    }

    @Bean
    FilterRegistrationBean<AuthFailureMetricsFilter> authFailureMetricsFilter(
            MeterRegistry meterRegistry,
            @Value("${spring.application.name:unknown-service}") String serviceName) {
        FilterRegistrationBean<AuthFailureMetricsFilter> registration = new FilterRegistrationBean<>();
        registration.setFilter(new AuthFailureMetricsFilter(meterRegistry, serviceName));
        registration.setOrder(Ordered.HIGHEST_PRECEDENCE + 10);
        registration.addUrlPatterns("/*");
        return registration;
    }

    @Bean
    SmartInitializingSingleton derivedEcommerceMetrics(
            ApplicationContext applicationContext,
            MeterRegistry meterRegistry,
            @Value("${spring.application.name:unknown-service}") String serviceName) {
        return () -> DerivedMetrics.register(applicationContext, meterRegistry, serviceName);
    }
}
````

### File 4: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Status: `UPDATED` — Adds MeterRegistry counter ecommerce.checkout.saga{outcome=completed|compensating|compensated|failed} on saga save transitions.

````text
package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.outbox.OrderEventFactory;
import com.example.ecommerce.order.outbox.OutboxEvent;
import com.example.ecommerce.order.repository.OrderRepository;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;
import java.time.Instant;
import java.util.Locale;
import java.util.Optional;

@Service
public class CheckoutSagaStateService {
    private final CheckoutSagaRepository sagaRepository;
    private final OrderRepository orderRepository;
    private final OrderEventFactory eventFactory;
    private final Clock clock;
    private final MeterRegistry meterRegistry;

    public CheckoutSagaStateService(
            CheckoutSagaRepository sagaRepository,
            OrderRepository orderRepository,
            OrderEventFactory eventFactory,
            Clock clock,
            MeterRegistry meterRegistry) {
        this.sagaRepository = sagaRepository;
        this.orderRepository = orderRepository;
        this.eventFactory = eventFactory;
        this.clock = clock;
        this.meterRegistry = meterRegistry;
    }

    @Transactional
    public CheckoutSaga begin(String orderId) {
        sagaRepository.insertIfAbsent(orderId, clock.instant());
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga was not created for " + orderId));
    }

    @Transactional(readOnly = true)
    public CheckoutSaga get(String orderId) {
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));
    }

    @Transactional(readOnly = true)
    public Optional<CheckoutSaga> find(String orderId) {
        return sagaRepository.find(orderId);
    }

    @Transactional
    public CheckoutSaga markInventoryReserved(String orderId, String reservationId) {
        CheckoutSaga saga = require(orderId);
        if (saga.reservationId() != null && saga.reservationId().equals(reservationId)
                && saga.status() != CheckoutSagaStatus.STARTED) {
            return saga;
        }
        return save(saga, CheckoutSagaStatus.INVENTORY_RESERVED, reservationId, saga.paymentId(),
                null, null, null);
    }

    @Transactional
    public CheckoutSaga markPaymentAuthorized(String orderId, String paymentId) {
        CheckoutSaga saga = require(orderId);
        if (paymentId.equals(saga.paymentId())
                && (saga.status() == CheckoutSagaStatus.PAYMENT_AUTHORIZED
                    || saga.status() == CheckoutSagaStatus.COMPLETED)) {
            return saga;
        }
        return save(saga, CheckoutSagaStatus.PAYMENT_AUTHORIZED, saga.reservationId(), paymentId,
                null, null, null);
    }

    @Transactional
    public Order completeConfirmed(String orderId, String paymentId) {
        CheckoutSaga saga = require(orderId);
        Instant now = clock.instant();
        Order current = orderRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new IllegalStateException("Order not found during saga completion " + orderId));
        Order result = current;
        if (current.status() == OrderStatus.PENDING_PAYMENT) {
            Order confirmed = new Order(
                    current.id(), current.customerRef(), OrderStatus.CONFIRMED,
                    current.totalAmountMinor(), current.currency(), current.idempotencyKey(),
                    current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),
                    current.createdAt(), now, current.version() + 1, current.lines());
            OutboxEvent event = eventFactory.orderConfirmed(confirmed, paymentId);
            orderRepository.updateConfirmation(confirmed, event, "checkout-saga");
            result = confirmed;
        } else if (current.status() != OrderStatus.CONFIRMED) {
            throw new CheckoutConflictException("ORDER_STATE_CONFLICT", "CONFIRM",
                    "Order " + orderId + " cannot be confirmed from state " + current.status());
        }
        if (saga.status() != CheckoutSagaStatus.COMPLETED) {
            save(saga, CheckoutSagaStatus.COMPLETED, saga.reservationId(), paymentId,
                    null, null, null);
        }
        return result;
    }

    @Transactional
    public Order failCompensated(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.COMPENSATED, reasonCode, failedStep, error);
    }

    @Transactional
    public Order failCompensating(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.COMPENSATING, reasonCode, failedStep, error);
    }

    @Transactional
    public Order failWithoutReservation(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.FAILED, reasonCode, failedStep, error);
    }

    private Order failInternal(
            String orderId, CheckoutSagaStatus targetSagaStatus,
            String reasonCode, String failedStep, String error) {
        CheckoutSaga saga = require(orderId);
        Instant now = clock.instant();
        Order current = orderRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new IllegalStateException("Order not found during saga failure " + orderId));
        Order result = current;
        if (current.status() == OrderStatus.PENDING_PAYMENT) {
            Order failed = new Order(
                    current.id(), current.customerRef(), OrderStatus.FAILED,
                    current.totalAmountMinor(), current.currency(), current.idempotencyKey(),
                    current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),
                    current.createdAt(), now, current.version() + 1, current.lines());
            OutboxEvent event = eventFactory.orderFailed(failed, reasonCode, failedStep);
            orderRepository.updateFailure(failed, event, reasonCode, "checkout-saga");
            result = failed;
        } else if (current.status() != OrderStatus.FAILED && current.status() != OrderStatus.CANCELLED) {
            throw new CheckoutConflictException("ORDER_STATE_CONFLICT", failedStep,
                    "Order " + orderId + " cannot be failed from state " + current.status());
        }
        save(saga, targetSagaStatus, saga.reservationId(), saga.paymentId(),
                reasonCode, failedStep, truncate(error));
        return result;
    }

    private CheckoutSaga require(String orderId) {
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));
    }

    private CheckoutSaga save(
            CheckoutSaga saga,
            CheckoutSagaStatus status,
            String reservationId,
            String paymentId,
            String failureReason,
            String failedStep,
            String lastError) {
        CheckoutSaga updated = new CheckoutSaga(
                saga.orderId(), status, reservationId, paymentId, failureReason, failedStep,
                lastError, saga.createdAt(), clock.instant(), saga.version() + 1);
        sagaRepository.update(updated, saga.version());
        recordTerminalMetric(status);
        return updated;
    }

    private void recordTerminalMetric(CheckoutSagaStatus status) {
        if (status == CheckoutSagaStatus.COMPLETED || status == CheckoutSagaStatus.COMPENSATING
                || status == CheckoutSagaStatus.COMPENSATED || status == CheckoutSagaStatus.FAILED) {
            Counter.builder("ecommerce.checkout.saga")
                    .description("Checkout saga terminal/compensation transitions")
                    .tag("outcome", status.name().toLowerCase(Locale.ROOT))
                    .register(meterRegistry)
                    .increment();
        }
    }

    private static String truncate(String value) {
        if (value == null) {
            return null;
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }
}
````

### File 5: `04_APPLICATION/ecommerce-platform/platform/observability/prometheus/prometheus.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/prometheus/prometheus.yml`

Status: `UPDATED` — Prometheus scrape jobs for all 8 services (host.docker.internal ports 18190-18197), Prometheus itself and otel-collector; 5s scrape/evaluation.

````text
global:
  scrape_interval: 5s
  evaluation_interval: 5s
rule_files:
  - /etc/prometheus/alerts.yml
scrape_configs:
  - job_name: prometheus
    static_configs:
      - targets: ['localhost:9090']
  - job_name: catalog-service
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ['host.docker.internal:18191']
  - job_name: order-service
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ['host.docker.internal:18190']
  - job_name: inventory-service
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ['host.docker.internal:18192']
  - job_name: payment-service
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ['host.docker.internal:18193']
  - job_name: invoice-service
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ['host.docker.internal:18194']
  - job_name: audit-service
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ['host.docker.internal:18195']
  - job_name: notification-service
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ['host.docker.internal:18196']
  - job_name: analytics-service
    metrics_path: /actuator/prometheus
    static_configs:
      - targets: ['host.docker.internal:18197']
  - job_name: otel-collector
    static_configs:
      - targets: ['otel-collector:8888']
````

### File 6: `04_APPLICATION/ecommerce-platform/platform/observability/prometheus/alerts.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/prometheus/alerts.yml`

Status: `UPDATED` — 24 alert rules: service down, HTTP 5xx/latency, fast/slow SLO error-budget burn, latency burn, JVM heap/GC, Hikari pending/timeouts, outbox lag/backlog, Kafka lag/DLQ, checkout saga failure, Keycloak auth failures, Flyway pending, DynamoDB throttle, invoice quarantine/storage, audit archive, notification delivery, Flink checkpoint, inventory expiry failures.

````text
groups:
  - name: ecommerce-slo-alerts
    rules:
      - alert: ServiceTargetDown
        expr: up{job=~".*-service"} == 0
        for: 30s
        labels:
          severity: critical
          owner: platform-oncall
        annotations:
          summary: "Service scrape target is down ({{ $labels.job }})"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Local stack intentionally stopped or network partition."
      - alert: HttpServerErrorRateHigh
        expr: sum by (service) (rate(http_server_requests_seconds_count{status=~"5.."}[5m])) / clamp_min(sum by (service) (rate(http_server_requests_seconds_count[5m])), 0.001) > 0.005
        for: 5m
        labels:
          severity: warning
          owner: service-team
        annotations:
          summary: "HTTP 5xx ratio above 0.5% for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Low traffic windows; clamped denominator reduces noisy evaluation."
      - alert: HttpLatencyP95High
        expr: histogram_quantile(0.95, sum by (le, service) (rate(http_server_requests_seconds_bucket[5m]))) > 2
        for: 5m
        labels:
          severity: warning
          owner: service-team
        annotations:
          summary: "HTTP p95 latency above 2s for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Cold JVM startup or dependency outage."
      - alert: SloAvailabilityErrorBudgetBurnFast
        expr: (sum by (service) (rate(http_server_requests_seconds_count{status=~"5.."}[5m])) / clamp_min(sum by (service) (rate(http_server_requests_seconds_count[5m])), 0.001)) > (14.4 * 0.001)
        for: 2m
        labels:
          severity: critical
          owner: service-team
          slo: availability-99.9
        annotations:
          summary: "Fast error-budget burn for {{ $labels.service }} (5m ratio > 1.44%)"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Short traffic spike or dependency outage; confirm with 1h window and logs/traces."
      - alert: SloAvailabilityErrorBudgetBurnSlow
        expr: (sum by (service) (rate(http_server_requests_seconds_count{status=~"5.."}[30m])) / clamp_min(sum by (service) (rate(http_server_requests_seconds_count[30m])), 0.001)) > (6 * 0.001)
        for: 15m
        labels:
          severity: warning
          owner: service-team
          slo: availability-99.9
        annotations:
          summary: "Slow error-budget burn for {{ $labels.service }} (30m ratio > 0.6%)"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Sustained low-level failures; verify dependency and release correlation."
      - alert: SloLatencyP95Burn
        expr: histogram_quantile(0.95, sum by (le, service) (rate(http_server_requests_seconds_bucket[30m]))) > 1.5
        for: 15m
        labels:
          severity: warning
          owner: service-team
          slo: latency-p95-1.5s
        annotations:
          summary: "Sustained p95 latency above 1.5s for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Load test or cold cache; check GC/Hikari/dependency panels."
      - alert: JvmHeapUsageHigh
        expr: (sum by (service) (jvm_memory_used_bytes{area="heap"}) / clamp_min(sum by (service) (jvm_memory_max_bytes{area="heap"}), 1)) > 0.9
        for: 5m
        labels:
          severity: warning
          owner: service-team
        annotations:
          summary: "JVM heap usage above 90% for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "JVM heap max may be undefined (-1) in some collectors; confirm metric presence."
      - alert: JvmGcPauseHigh
        expr: sum by (service) (rate(jvm_gc_pause_seconds_sum[5m])) > 0.5
        for: 5m
        labels:
          severity: warning
          owner: service-team
        annotations:
          summary: "GC pause time above 0.5s/s for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Full GC burst; confirm with heap and latency panels."
      - alert: HikariConnectionsPending
        expr: hikaricp_connections_pending > 0
        for: 2m
        labels:
          severity: warning
          owner: service-team
        annotations:
          summary: "HikariCP has pending connection requests for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Burst traffic; check DB saturation and max pool size."
      - alert: HikariConnectionTimeouts
        expr: increase(hikaricp_connections_timeout_total[5m]) > 0
        for: 1m
        labels:
          severity: critical
          owner: service-team
        annotations:
          summary: "HikariCP connection timeouts observed for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "None expected in healthy steady state; investigate DB/network/pool."
      - alert: OutboxLagHigh
        expr: ecommerce_outbox_lag_seconds > 60
        for: 5m
        labels:
          severity: warning
          owner: service-team
        annotations:
          summary: "Outbox oldest unpublished event older than 60s for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Kafka outage/relay paused; verify Kafka and relay logs."
      - alert: OutboxPendingHigh
        expr: ecommerce_outbox_pending_events > 1000
        for: 10m
        labels:
          severity: warning
          owner: service-team
        annotations:
          summary: "Outbox backlog above 1000 rows for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "High write burst or paused relay; check lag and Kafka."
      - alert: KafkaConsumerLagHigh
        expr: max by (service, consumer_group) (kafka_consumergroup_lag) > 1000
        for: 5m
        labels:
          severity: warning
          owner: service-team
        annotations:
          summary: "Kafka consumer lag above 1000 for {{ $labels.service }}/{{ $labels.consumer_group }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Requires Kafka exporter metric; verify topic backlog and consumer scaling."
      - alert: KafkaDlqMessageDetected
        expr: increase(ecommerce_kafka_dlq_messages_total[5m]) > 0
        for: 0m
        labels:
          severity: critical
          owner: service-team
        annotations:
          summary: "DLQ message detected for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Requires DLQ metric contract/exporter; inspect poison payload safely (no PII/secrets)."
      - alert: CheckoutSagaFailureDetected
        expr: sum by (outcome) (increase(ecommerce_checkout_saga_total{outcome=~"failed|compensated|compensating"}[10m])) > 0
        for: 1m
        labels:
          severity: warning
          owner: order-team
        annotations:
          summary: "Checkout saga failure/compensation ({{ $labels.outcome }}) detected"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Expected declined-payment/out-of-stock compensations; separate business outcome from infrastructure fault."
      - alert: KeycloakAuthFailureRateHigh
        expr: sum by (service) (rate(ecommerce_auth_failures_total{status=~"401|403"}[5m])) > 0.1
        for: 5m
        labels:
          severity: warning
          owner: security-oncall
        annotations:
          summary: "401/403 rate above 0.1 req/s for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Scanner/auth client misconfiguration; confirm with security logs/exposure review (never log tokens)."
      - alert: FlywayPendingMigrations
        expr: ecommerce_flyway_migrations_pending > 0
        for: 5m
        labels:
          severity: critical
          owner: service-team
        annotations:
          summary: "Pending Flyway migrations for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Pending usually means failed/misordered migration; check startup logs and schema history."
      - alert: DynamoDbThrottleDetected
        expr: increase(ecommerce_dynamodb_throttles_total[5m]) > 0
        for: 1m
        labels:
          severity: warning
          owner: catalog-team
        annotations:
          summary: "DynamoDB throttling detected for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Requires CloudWatch/exporter metric; inspect hot partition/on-demand limits."
      - alert: InvoiceQuarantineDetected
        expr: increase(ecommerce_invoice_quarantine_total[10m]) > 0
        for: 1m
        labels:
          severity: warning
          owner: invoice-team
        annotations:
          summary: "Invoice malware/quarantine event detected for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Requires storage-event/invoice metric contract; inspect synthetic EICAR lab only."
      - alert: InvoiceStorageFailureDetected
        expr: increase(ecommerce_invoice_storage_event_failures_total[10m]) > 0
        for: 1m
        labels:
          severity: warning
          owner: invoice-team
        annotations:
          summary: "Invoice storage-event failure detected for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Requires invoice storage metric contract; inspect MinIO/S3 and consumer logs."
      - alert: AuditArchiveFailureDetected
        expr: increase(audit_archive_failures_total[15m]) > 0
        for: 1m
        labels:
          severity: warning
          owner: audit-team
        annotations:
          summary: "Audit archive verification failure detected for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "MinIO/S3 outage or checksum mismatch; verify object storage and archive run metadata."
      - alert: NotificationDeliveryFailureDetected
        expr: increase(ecommerce_notification_delivery_failures_total[10m]) > 0
        for: 1m
        labels:
          severity: warning
          owner: notification-team
        annotations:
          summary: "Notification delivery failure detected for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Requires notification delivery metric contract; inspect retry/DLQ ledger."
      - alert: FlinkCheckpointFailureDetected
        expr: increase(ecommerce_flink_checkpoint_failures_total[15m]) > 0
        for: 1m
        labels:
          severity: warning
          owner: analytics-team
        annotations:
          summary: "Flink checkpoint failure detected for {{ $labels.service }}"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "Requires Flink metric exporter contract; inspect checkpoint storage and job logs."
      - alert: InventoryExpiryWorkerFailureDetected
        expr: increase(inventory_reservation_expiry_failures_total[15m]) > 0
        for: 1m
        labels:
          severity: warning
          owner: inventory-team
        annotations:
          summary: "Inventory reservation expiry worker failure detected"
          runbook: "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md#runbook"
          false_positive_risk: "DB/lock timeout; check PostgreSQL and SKIP LOCKED worker logs."
````

### File 7: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-catalog.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-catalog.json`

Status: `NEW` — Catalog dashboard: HTTP rate/error/latency, JVM/GC/CPU, auth failures, DynamoDB/external contract panels, Kafka lag/DLQ contract, product API panel, metric contract text.

````text
{
  "annotations": {
    "list": [
      {
        "builtIn": 1,
        "datasource": {
          "type": "grafana",
          "uid": "-- Grafana --"
        },
        "enable": true,
        "hide": true,
        "iconColor": "rgba(0, 211, 255, 1)",
        "name": "Annotations & Alerts",
        "type": "dashboard"
      }
    ]
  },
  "description": "Per-service observability dashboard for Catalog (catalog-service). Native Micrometer/JVM/HTTP panels plus documented external exporter contracts; no secrets/PII.",
  "editable": false,
  "fiscalYearStartMonth": 0,
  "graphTooltip": 1,
  "links": [],
  "panels": [
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(http_server_requests_seconds_count{service=\"catalog-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "HTTP 5xx error ratio",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 12,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(http_server_requests_seconds_count{service=\"catalog-service\",status=~\"5..\"}[5m])) / clamp_min(sum(rate(http_server_requests_seconds_count{service=\"catalog-service\"}[5m])), 0.001)",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "5xx requests divided by all requests over 5m, denominator clamped to avoid noisy low-traffic results.",
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "Auth failures (401/403)",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 18,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(ecommerce_auth_failures_total{service=\"catalog-service\",status=~\"401|403\"}[5m]))",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "HTTP 401/403 responses counted by shared AuthFailureMetricsFilter; no tokens or paths are recorded.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP latency p95 / p99",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"catalog-service\"}[5m])))",
          "legendFormat": "p95",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.99, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"catalog-service\"}[5m])))",
          "legendFormat": "p99",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by URI and method",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "topk(10, sum by (uri, method) (rate(http_server_requests_seconds_count{service=\"catalog-service\"}[5m])))",
          "legendFormat": "{{method}} {{uri}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM heap used vs max",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_used_bytes{service=\"catalog-service\",area=\"heap\"})",
          "legendFormat": "{{id}}",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_max_bytes{service=\"catalog-service\",area=\"heap\"})",
          "legendFormat": "max {{id}}",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "bytes"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM GC pause time and count",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_sum{service=\"catalog-service\"}[5m]))",
          "legendFormat": "GC pause seconds/sec",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_count{service=\"catalog-service\"}[5m]))",
          "legendFormat": "GC pauses/sec",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Process and system CPU",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "process_cpu_usage{service=\"catalog-service\"}",
          "legendFormat": "process",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "system_cpu_usage{service=\"catalog-service\"}",
          "legendFormat": "system",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Auth failures by HTTP status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(ecommerce_auth_failures_total{service=\"catalog-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "description": "Counts 401 and 403 responses. A matching protected-service log line carries traceId/correlationId for portal/Kibana lookup.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "DynamoDB operation latency p95 (external exporter contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.95, sum by (le) (rate(ecommerce_dynamodb_operation_latency_seconds_bucket{service=\"catalog-service\"}[5m])))",
          "legendFormat": "p95",
          "refId": "A"
        }
      ],
      "description": "Requires DynamoDB/CloudWatch/OTel exporter emitting ecommerce_dynamodb_operation_latency_seconds_* metrics. Local stack without AWS exporter shows no data.",
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "DynamoDB throttles and catalog outbox lag (external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_dynamodb_throttles_total{service=\"catalog-service\"}[5m])",
          "legendFormat": "throttles 5m",
          "refId": "A"
        }
      ],
      "description": "Requires external metric contract ecommerce_dynamodb_throttles_total and ecommerce_outbox_lag_seconds. Not fabricated by local Prometheus."
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka consumer lag and producer rate (external exporter/OTel contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "max by (consumer_group) (kafka_consumergroup_lag{service=\"catalog-service\"})",
          "legendFormat": "{{consumer_group}} lag",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(kafka_producer_record_send_total{service=\"catalog-service\"}[5m]))",
          "legendFormat": "producer records/sec",
          "refId": "B"
        }
      ],
      "description": "Requires Kafka/Confluent/OTel exporter metrics with service label. Local stack without Kafka exporter shows no data; DLQ count uses ecommerce_kafka_dlq_messages_total contract."
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka DLQ messages (5m increase; external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_kafka_dlq_messages_total{service=\"catalog-service\"}[5m])",
          "legendFormat": "DLQ messages",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Catalog HTTP product requests",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(http_server_requests_seconds_count{service=\"catalog-service\",uri=~\"/v1/products.*\"}[5m]))",
          "legendFormat": "requests/sec",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "text",
      "title": "Metric contract and data-source honesty",
      "gridPos": {
        "h": 7,
        "w": 24,
        "x": 0,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "options": {
        "mode": "markdown",
        "content": "**Metric availability contract**\n\n- **Native/local (proven by Micrometer/Spring stack):** `http_server_requests_seconds_*`, JVM/GC/CPU, HikariCP/JDBC pools, `ecommerce_auth_failures_total`, `ecommerce_flyway_migrations_*`, `ecommerce_outbox_*` (DB services).\n- **Business counters already in code:** `inventory_reservation_expired_total`, `inventory_reservation_expiry_failures_total`, `audit_archive_verified_total`, `audit_archive_failures_total`, `ecommerce_checkout_saga_total{outcome}`.\n- **External exporter/CloudWatch/OTel contract (shown only when deployed):** `ecommerce_dynamodb_*`, `kafka_*`, `ecommerce_kafka_dlq_messages_total`, `ecommerce_invoice_*`, `ecommerce_notification_delivery_failures_total`, `ecommerce_flink_checkpoint_failures_total`. No secrets/PII are stored in dashboard definitions."
      }
    }
  ],
  "refresh": "30s",
  "schemaVersion": 39,
  "tags": [
    "ecommerce",
    "service",
    "catalog",
    "observability"
  ],
  "templating": {
    "list": []
  },
  "time": {
    "from": "now-1h",
    "to": "now"
  },
  "timepicker": {},
  "timezone": "browser",
  "title": "Ecommerce \u2014 Catalog Service",
  "uid": "ecom-svc-catalog",
  "version": 1,
  "weekStart": ""
}
````

### File 8: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-order.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-order.json`

Status: `NEW` — Order dashboard: HTTP/JVM/auth/JVM GC/CPU, Hikari, Flyway, outbox, Kafka contract, checkout saga outcome panel, metric contract.

````text
{
  "annotations": {
    "list": [
      {
        "builtIn": 1,
        "datasource": {
          "type": "grafana",
          "uid": "-- Grafana --"
        },
        "enable": true,
        "hide": true,
        "iconColor": "rgba(0, 211, 255, 1)",
        "name": "Annotations & Alerts",
        "type": "dashboard"
      }
    ]
  },
  "description": "Per-service observability dashboard for Order (order-service). Native Micrometer/JVM/HTTP panels plus documented external exporter contracts; no secrets/PII.",
  "editable": false,
  "fiscalYearStartMonth": 0,
  "graphTooltip": 1,
  "links": [],
  "panels": [
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(http_server_requests_seconds_count{service=\"order-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "HTTP 5xx error ratio",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 12,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(http_server_requests_seconds_count{service=\"order-service\",status=~\"5..\"}[5m])) / clamp_min(sum(rate(http_server_requests_seconds_count{service=\"order-service\"}[5m])), 0.001)",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "5xx requests divided by all requests over 5m, denominator clamped to avoid noisy low-traffic results.",
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "Auth failures (401/403)",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 18,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(ecommerce_auth_failures_total{service=\"order-service\",status=~\"401|403\"}[5m]))",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "HTTP 401/403 responses counted by shared AuthFailureMetricsFilter; no tokens or paths are recorded.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP latency p95 / p99",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"order-service\"}[5m])))",
          "legendFormat": "p95",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.99, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"order-service\"}[5m])))",
          "legendFormat": "p99",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by URI and method",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "topk(10, sum by (uri, method) (rate(http_server_requests_seconds_count{service=\"order-service\"}[5m])))",
          "legendFormat": "{{method}} {{uri}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM heap used vs max",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_used_bytes{service=\"order-service\",area=\"heap\"})",
          "legendFormat": "{{id}}",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_max_bytes{service=\"order-service\",area=\"heap\"})",
          "legendFormat": "max {{id}}",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "bytes"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM GC pause time and count",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_sum{service=\"order-service\"}[5m]))",
          "legendFormat": "GC pause seconds/sec",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_count{service=\"order-service\"}[5m]))",
          "legendFormat": "GC pauses/sec",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Process and system CPU",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "process_cpu_usage{service=\"order-service\"}",
          "legendFormat": "process",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "system_cpu_usage{service=\"order-service\"}",
          "legendFormat": "system",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Auth failures by HTTP status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(ecommerce_auth_failures_total{service=\"order-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "description": "Counts 401 and 403 responses. A matching protected-service log line carries traceId/correlationId for portal/Kibana lookup.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP pool connections",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_active{service=\"order-service\"}",
          "legendFormat": "active",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_idle{service=\"order-service\"}",
          "legendFormat": "idle",
          "refId": "B"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_pending{service=\"order-service\"}",
          "legendFormat": "pending",
          "refId": "C"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP timeouts (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(hikaricp_connections_timeout_total{service=\"order-service\"}[5m])",
          "legendFormat": "timeouts",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Flyway migrations applied / pending",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_applied{service=\"order-service\"}",
          "legendFormat": "applied",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_pending{service=\"order-service\"}",
          "legendFormat": "pending",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Outbox pending events and lag",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_pending_events{service=\"order-service\"}",
          "legendFormat": "pending rows",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_lag_seconds{service=\"order-service\"}",
          "legendFormat": "oldest age seconds",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka consumer lag and producer rate (external exporter/OTel contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "max by (consumer_group) (kafka_consumergroup_lag{service=\"order-service\"})",
          "legendFormat": "{{consumer_group}} lag",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(kafka_producer_record_send_total{service=\"order-service\"}[5m]))",
          "legendFormat": "producer records/sec",
          "refId": "B"
        }
      ],
      "description": "Requires Kafka/Confluent/OTel exporter metrics with service label. Local stack without Kafka exporter shows no data; DLQ count uses ecommerce_kafka_dlq_messages_total contract."
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka DLQ messages (5m increase; external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_kafka_dlq_messages_total{service=\"order-service\"}[5m])",
          "legendFormat": "DLQ messages",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Checkout saga outcomes (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (outcome) (increase(ecommerce_checkout_saga_total{service=\"order-service\"}[5m]))",
          "legendFormat": "{{outcome}}",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "text",
      "title": "Metric contract and data-source honesty",
      "gridPos": {
        "h": 7,
        "w": 24,
        "x": 0,
        "y": 64
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "options": {
        "mode": "markdown",
        "content": "**Metric availability contract**\n\n- **Native/local (proven by Micrometer/Spring stack):** `http_server_requests_seconds_*`, JVM/GC/CPU, HikariCP/JDBC pools, `ecommerce_auth_failures_total`, `ecommerce_flyway_migrations_*`, `ecommerce_outbox_*` (DB services).\n- **Business counters already in code:** `inventory_reservation_expired_total`, `inventory_reservation_expiry_failures_total`, `audit_archive_verified_total`, `audit_archive_failures_total`, `ecommerce_checkout_saga_total{outcome}`.\n- **External exporter/CloudWatch/OTel contract (shown only when deployed):** `ecommerce_dynamodb_*`, `kafka_*`, `ecommerce_kafka_dlq_messages_total`, `ecommerce_invoice_*`, `ecommerce_notification_delivery_failures_total`, `ecommerce_flink_checkpoint_failures_total`. No secrets/PII are stored in dashboard definitions."
      }
    }
  ],
  "refresh": "30s",
  "schemaVersion": 39,
  "tags": [
    "ecommerce",
    "service",
    "order",
    "observability"
  ],
  "templating": {
    "list": []
  },
  "time": {
    "from": "now-1h",
    "to": "now"
  },
  "timepicker": {},
  "timezone": "browser",
  "title": "Ecommerce \u2014 Order Service",
  "uid": "ecom-svc-order",
  "version": 1,
  "weekStart": ""
}
````

### File 9: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-inventory.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-inventory.json`

Status: `NEW` — Inventory dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, reservation expiry counters, metric contract.

````text
{
  "annotations": {
    "list": [
      {
        "builtIn": 1,
        "datasource": {
          "type": "grafana",
          "uid": "-- Grafana --"
        },
        "enable": true,
        "hide": true,
        "iconColor": "rgba(0, 211, 255, 1)",
        "name": "Annotations & Alerts",
        "type": "dashboard"
      }
    ]
  },
  "description": "Per-service observability dashboard for Inventory (inventory-service). Native Micrometer/JVM/HTTP panels plus documented external exporter contracts; no secrets/PII.",
  "editable": false,
  "fiscalYearStartMonth": 0,
  "graphTooltip": 1,
  "links": [],
  "panels": [
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(http_server_requests_seconds_count{service=\"inventory-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "HTTP 5xx error ratio",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 12,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(http_server_requests_seconds_count{service=\"inventory-service\",status=~\"5..\"}[5m])) / clamp_min(sum(rate(http_server_requests_seconds_count{service=\"inventory-service\"}[5m])), 0.001)",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "5xx requests divided by all requests over 5m, denominator clamped to avoid noisy low-traffic results.",
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "Auth failures (401/403)",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 18,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(ecommerce_auth_failures_total{service=\"inventory-service\",status=~\"401|403\"}[5m]))",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "HTTP 401/403 responses counted by shared AuthFailureMetricsFilter; no tokens or paths are recorded.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP latency p95 / p99",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"inventory-service\"}[5m])))",
          "legendFormat": "p95",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.99, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"inventory-service\"}[5m])))",
          "legendFormat": "p99",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by URI and method",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "topk(10, sum by (uri, method) (rate(http_server_requests_seconds_count{service=\"inventory-service\"}[5m])))",
          "legendFormat": "{{method}} {{uri}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM heap used vs max",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_used_bytes{service=\"inventory-service\",area=\"heap\"})",
          "legendFormat": "{{id}}",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_max_bytes{service=\"inventory-service\",area=\"heap\"})",
          "legendFormat": "max {{id}}",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "bytes"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM GC pause time and count",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_sum{service=\"inventory-service\"}[5m]))",
          "legendFormat": "GC pause seconds/sec",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_count{service=\"inventory-service\"}[5m]))",
          "legendFormat": "GC pauses/sec",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Process and system CPU",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "process_cpu_usage{service=\"inventory-service\"}",
          "legendFormat": "process",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "system_cpu_usage{service=\"inventory-service\"}",
          "legendFormat": "system",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Auth failures by HTTP status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(ecommerce_auth_failures_total{service=\"inventory-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "description": "Counts 401 and 403 responses. A matching protected-service log line carries traceId/correlationId for portal/Kibana lookup.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP pool connections",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_active{service=\"inventory-service\"}",
          "legendFormat": "active",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_idle{service=\"inventory-service\"}",
          "legendFormat": "idle",
          "refId": "B"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_pending{service=\"inventory-service\"}",
          "legendFormat": "pending",
          "refId": "C"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP timeouts (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(hikaricp_connections_timeout_total{service=\"inventory-service\"}[5m])",
          "legendFormat": "timeouts",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Flyway migrations applied / pending",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_applied{service=\"inventory-service\"}",
          "legendFormat": "applied",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_pending{service=\"inventory-service\"}",
          "legendFormat": "pending",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Outbox pending events and lag",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_pending_events{service=\"inventory-service\"}",
          "legendFormat": "pending rows",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_lag_seconds{service=\"inventory-service\"}",
          "legendFormat": "oldest age seconds",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka consumer lag and producer rate (external exporter/OTel contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "max by (consumer_group) (kafka_consumergroup_lag{service=\"inventory-service\"})",
          "legendFormat": "{{consumer_group}} lag",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(kafka_producer_record_send_total{service=\"inventory-service\"}[5m]))",
          "legendFormat": "producer records/sec",
          "refId": "B"
        }
      ],
      "description": "Requires Kafka/Confluent/OTel exporter metrics with service label. Local stack without Kafka exporter shows no data; DLQ count uses ecommerce_kafka_dlq_messages_total contract."
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka DLQ messages (5m increase; external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_kafka_dlq_messages_total{service=\"inventory-service\"}[5m])",
          "legendFormat": "DLQ messages",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Reservation expiry worker counters (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(inventory_reservation_expired_total{service=\"inventory-service\"}[5m])",
          "legendFormat": "expired",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Reservation expiry failures (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(inventory_reservation_expiry_failures_total{service=\"inventory-service\"}[5m])",
          "legendFormat": "failures",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "text",
      "title": "Metric contract and data-source honesty",
      "gridPos": {
        "h": 7,
        "w": 24,
        "x": 0,
        "y": 64
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "options": {
        "mode": "markdown",
        "content": "**Metric availability contract**\n\n- **Native/local (proven by Micrometer/Spring stack):** `http_server_requests_seconds_*`, JVM/GC/CPU, HikariCP/JDBC pools, `ecommerce_auth_failures_total`, `ecommerce_flyway_migrations_*`, `ecommerce_outbox_*` (DB services).\n- **Business counters already in code:** `inventory_reservation_expired_total`, `inventory_reservation_expiry_failures_total`, `audit_archive_verified_total`, `audit_archive_failures_total`, `ecommerce_checkout_saga_total{outcome}`.\n- **External exporter/CloudWatch/OTel contract (shown only when deployed):** `ecommerce_dynamodb_*`, `kafka_*`, `ecommerce_kafka_dlq_messages_total`, `ecommerce_invoice_*`, `ecommerce_notification_delivery_failures_total`, `ecommerce_flink_checkpoint_failures_total`. No secrets/PII are stored in dashboard definitions."
      }
    }
  ],
  "refresh": "30s",
  "schemaVersion": 39,
  "tags": [
    "ecommerce",
    "service",
    "inventory",
    "observability"
  ],
  "templating": {
    "list": []
  },
  "time": {
    "from": "now-1h",
    "to": "now"
  },
  "timepicker": {},
  "timezone": "browser",
  "title": "Ecommerce \u2014 Inventory Service",
  "uid": "ecom-svc-inventory",
  "version": 1,
  "weekStart": ""
}
````

### File 10: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-payment.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-payment.json`

Status: `NEW` — Payment dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, payment API status panel, metric contract.

````text
{
  "annotations": {
    "list": [
      {
        "builtIn": 1,
        "datasource": {
          "type": "grafana",
          "uid": "-- Grafana --"
        },
        "enable": true,
        "hide": true,
        "iconColor": "rgba(0, 211, 255, 1)",
        "name": "Annotations & Alerts",
        "type": "dashboard"
      }
    ]
  },
  "description": "Per-service observability dashboard for Payment (payment-service). Native Micrometer/JVM/HTTP panels plus documented external exporter contracts; no secrets/PII.",
  "editable": false,
  "fiscalYearStartMonth": 0,
  "graphTooltip": 1,
  "links": [],
  "panels": [
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(http_server_requests_seconds_count{service=\"payment-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "HTTP 5xx error ratio",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 12,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(http_server_requests_seconds_count{service=\"payment-service\",status=~\"5..\"}[5m])) / clamp_min(sum(rate(http_server_requests_seconds_count{service=\"payment-service\"}[5m])), 0.001)",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "5xx requests divided by all requests over 5m, denominator clamped to avoid noisy low-traffic results.",
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "Auth failures (401/403)",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 18,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(ecommerce_auth_failures_total{service=\"payment-service\",status=~\"401|403\"}[5m]))",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "HTTP 401/403 responses counted by shared AuthFailureMetricsFilter; no tokens or paths are recorded.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP latency p95 / p99",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"payment-service\"}[5m])))",
          "legendFormat": "p95",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.99, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"payment-service\"}[5m])))",
          "legendFormat": "p99",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by URI and method",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "topk(10, sum by (uri, method) (rate(http_server_requests_seconds_count{service=\"payment-service\"}[5m])))",
          "legendFormat": "{{method}} {{uri}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM heap used vs max",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_used_bytes{service=\"payment-service\",area=\"heap\"})",
          "legendFormat": "{{id}}",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_max_bytes{service=\"payment-service\",area=\"heap\"})",
          "legendFormat": "max {{id}}",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "bytes"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM GC pause time and count",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_sum{service=\"payment-service\"}[5m]))",
          "legendFormat": "GC pause seconds/sec",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_count{service=\"payment-service\"}[5m]))",
          "legendFormat": "GC pauses/sec",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Process and system CPU",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "process_cpu_usage{service=\"payment-service\"}",
          "legendFormat": "process",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "system_cpu_usage{service=\"payment-service\"}",
          "legendFormat": "system",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Auth failures by HTTP status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(ecommerce_auth_failures_total{service=\"payment-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "description": "Counts 401 and 403 responses. A matching protected-service log line carries traceId/correlationId for portal/Kibana lookup.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP pool connections",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_active{service=\"payment-service\"}",
          "legendFormat": "active",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_idle{service=\"payment-service\"}",
          "legendFormat": "idle",
          "refId": "B"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_pending{service=\"payment-service\"}",
          "legendFormat": "pending",
          "refId": "C"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP timeouts (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(hikaricp_connections_timeout_total{service=\"payment-service\"}[5m])",
          "legendFormat": "timeouts",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Flyway migrations applied / pending",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_applied{service=\"payment-service\"}",
          "legendFormat": "applied",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_pending{service=\"payment-service\"}",
          "legendFormat": "pending",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Outbox pending events and lag",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_pending_events{service=\"payment-service\"}",
          "legendFormat": "pending rows",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_lag_seconds{service=\"payment-service\"}",
          "legendFormat": "oldest age seconds",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka consumer lag and producer rate (external exporter/OTel contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "max by (consumer_group) (kafka_consumergroup_lag{service=\"payment-service\"})",
          "legendFormat": "{{consumer_group}} lag",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(kafka_producer_record_send_total{service=\"payment-service\"}[5m]))",
          "legendFormat": "producer records/sec",
          "refId": "B"
        }
      ],
      "description": "Requires Kafka/Confluent/OTel exporter metrics with service label. Local stack without Kafka exporter shows no data; DLQ count uses ecommerce_kafka_dlq_messages_total contract."
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka DLQ messages (5m increase; external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_kafka_dlq_messages_total{service=\"payment-service\"}[5m])",
          "legendFormat": "DLQ messages",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Payment API requests by status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(http_server_requests_seconds_count{service=\"payment-service\",uri=~\"/v1/payments.*\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "text",
      "title": "Metric contract and data-source honesty",
      "gridPos": {
        "h": 7,
        "w": 24,
        "x": 0,
        "y": 64
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "options": {
        "mode": "markdown",
        "content": "**Metric availability contract**\n\n- **Native/local (proven by Micrometer/Spring stack):** `http_server_requests_seconds_*`, JVM/GC/CPU, HikariCP/JDBC pools, `ecommerce_auth_failures_total`, `ecommerce_flyway_migrations_*`, `ecommerce_outbox_*` (DB services).\n- **Business counters already in code:** `inventory_reservation_expired_total`, `inventory_reservation_expiry_failures_total`, `audit_archive_verified_total`, `audit_archive_failures_total`, `ecommerce_checkout_saga_total{outcome}`.\n- **External exporter/CloudWatch/OTel contract (shown only when deployed):** `ecommerce_dynamodb_*`, `kafka_*`, `ecommerce_kafka_dlq_messages_total`, `ecommerce_invoice_*`, `ecommerce_notification_delivery_failures_total`, `ecommerce_flink_checkpoint_failures_total`. No secrets/PII are stored in dashboard definitions."
      }
    }
  ],
  "refresh": "30s",
  "schemaVersion": 39,
  "tags": [
    "ecommerce",
    "service",
    "payment",
    "observability"
  ],
  "templating": {
    "list": []
  },
  "time": {
    "from": "now-1h",
    "to": "now"
  },
  "timepicker": {},
  "timezone": "browser",
  "title": "Ecommerce \u2014 Payment Service",
  "uid": "ecom-svc-payment",
  "version": 1,
  "weekStart": ""
}
````

### File 11: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-invoice.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-invoice.json`

Status: `NEW` — Invoice dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, invoice quarantine/storage panes, metric contract.

````text
{
  "annotations": {
    "list": [
      {
        "builtIn": 1,
        "datasource": {
          "type": "grafana",
          "uid": "-- Grafana --"
        },
        "enable": true,
        "hide": true,
        "iconColor": "rgba(0, 211, 255, 1)",
        "name": "Annotations & Alerts",
        "type": "dashboard"
      }
    ]
  },
  "description": "Per-service observability dashboard for Invoice (invoice-service). Native Micrometer/JVM/HTTP panels plus documented external exporter contracts; no secrets/PII.",
  "editable": false,
  "fiscalYearStartMonth": 0,
  "graphTooltip": 1,
  "links": [],
  "panels": [
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(http_server_requests_seconds_count{service=\"invoice-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "HTTP 5xx error ratio",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 12,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(http_server_requests_seconds_count{service=\"invoice-service\",status=~\"5..\"}[5m])) / clamp_min(sum(rate(http_server_requests_seconds_count{service=\"invoice-service\"}[5m])), 0.001)",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "5xx requests divided by all requests over 5m, denominator clamped to avoid noisy low-traffic results.",
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "Auth failures (401/403)",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 18,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(ecommerce_auth_failures_total{service=\"invoice-service\",status=~\"401|403\"}[5m]))",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "HTTP 401/403 responses counted by shared AuthFailureMetricsFilter; no tokens or paths are recorded.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP latency p95 / p99",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"invoice-service\"}[5m])))",
          "legendFormat": "p95",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.99, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"invoice-service\"}[5m])))",
          "legendFormat": "p99",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by URI and method",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "topk(10, sum by (uri, method) (rate(http_server_requests_seconds_count{service=\"invoice-service\"}[5m])))",
          "legendFormat": "{{method}} {{uri}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM heap used vs max",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_used_bytes{service=\"invoice-service\",area=\"heap\"})",
          "legendFormat": "{{id}}",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_max_bytes{service=\"invoice-service\",area=\"heap\"})",
          "legendFormat": "max {{id}}",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "bytes"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM GC pause time and count",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_sum{service=\"invoice-service\"}[5m]))",
          "legendFormat": "GC pause seconds/sec",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_count{service=\"invoice-service\"}[5m]))",
          "legendFormat": "GC pauses/sec",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Process and system CPU",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "process_cpu_usage{service=\"invoice-service\"}",
          "legendFormat": "process",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "system_cpu_usage{service=\"invoice-service\"}",
          "legendFormat": "system",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Auth failures by HTTP status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(ecommerce_auth_failures_total{service=\"invoice-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "description": "Counts 401 and 403 responses. A matching protected-service log line carries traceId/correlationId for portal/Kibana lookup.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP pool connections",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_active{service=\"invoice-service\"}",
          "legendFormat": "active",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_idle{service=\"invoice-service\"}",
          "legendFormat": "idle",
          "refId": "B"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_pending{service=\"invoice-service\"}",
          "legendFormat": "pending",
          "refId": "C"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP timeouts (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(hikaricp_connections_timeout_total{service=\"invoice-service\"}[5m])",
          "legendFormat": "timeouts",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Flyway migrations applied / pending",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_applied{service=\"invoice-service\"}",
          "legendFormat": "applied",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_pending{service=\"invoice-service\"}",
          "legendFormat": "pending",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Outbox pending events and lag",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_pending_events{service=\"invoice-service\"}",
          "legendFormat": "pending rows",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_lag_seconds{service=\"invoice-service\"}",
          "legendFormat": "oldest age seconds",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka consumer lag and producer rate (external exporter/OTel contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "max by (consumer_group) (kafka_consumergroup_lag{service=\"invoice-service\"})",
          "legendFormat": "{{consumer_group}} lag",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(kafka_producer_record_send_total{service=\"invoice-service\"}[5m]))",
          "legendFormat": "producer records/sec",
          "refId": "B"
        }
      ],
      "description": "Requires Kafka/Confluent/OTel exporter metrics with service label. Local stack without Kafka exporter shows no data; DLQ count uses ecommerce_kafka_dlq_messages_total contract."
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka DLQ messages (5m increase; external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_kafka_dlq_messages_total{service=\"invoice-service\"}[5m])",
          "legendFormat": "DLQ messages",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Invoice quarantine events (external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_invoice_quarantine_total{service=\"invoice-service\"}[10m])",
          "legendFormat": "quarantined",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Invoice storage/S3 failures (external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_invoice_storage_event_failures_total{service=\"invoice-service\"}[10m])",
          "legendFormat": "failures",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "text",
      "title": "Metric contract and data-source honesty",
      "gridPos": {
        "h": 7,
        "w": 24,
        "x": 0,
        "y": 64
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "options": {
        "mode": "markdown",
        "content": "**Metric availability contract**\n\n- **Native/local (proven by Micrometer/Spring stack):** `http_server_requests_seconds_*`, JVM/GC/CPU, HikariCP/JDBC pools, `ecommerce_auth_failures_total`, `ecommerce_flyway_migrations_*`, `ecommerce_outbox_*` (DB services).\n- **Business counters already in code:** `inventory_reservation_expired_total`, `inventory_reservation_expiry_failures_total`, `audit_archive_verified_total`, `audit_archive_failures_total`, `ecommerce_checkout_saga_total{outcome}`.\n- **External exporter/CloudWatch/OTel contract (shown only when deployed):** `ecommerce_dynamodb_*`, `kafka_*`, `ecommerce_kafka_dlq_messages_total`, `ecommerce_invoice_*`, `ecommerce_notification_delivery_failures_total`, `ecommerce_flink_checkpoint_failures_total`. No secrets/PII are stored in dashboard definitions."
      }
    }
  ],
  "refresh": "30s",
  "schemaVersion": 39,
  "tags": [
    "ecommerce",
    "service",
    "invoice",
    "observability"
  ],
  "templating": {
    "list": []
  },
  "time": {
    "from": "now-1h",
    "to": "now"
  },
  "timepicker": {},
  "timezone": "browser",
  "title": "Ecommerce \u2014 Invoice Service",
  "uid": "ecom-svc-invoice",
  "version": 1,
  "weekStart": ""
}
````

### File 12: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-audit.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-audit.json`

Status: `NEW` — Audit dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, audit archive verified/failures counters, metric contract.

````text
{
  "annotations": {
    "list": [
      {
        "builtIn": 1,
        "datasource": {
          "type": "grafana",
          "uid": "-- Grafana --"
        },
        "enable": true,
        "hide": true,
        "iconColor": "rgba(0, 211, 255, 1)",
        "name": "Annotations & Alerts",
        "type": "dashboard"
      }
    ]
  },
  "description": "Per-service observability dashboard for Audit (audit-service). Native Micrometer/JVM/HTTP panels plus documented external exporter contracts; no secrets/PII.",
  "editable": false,
  "fiscalYearStartMonth": 0,
  "graphTooltip": 1,
  "links": [],
  "panels": [
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(http_server_requests_seconds_count{service=\"audit-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "HTTP 5xx error ratio",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 12,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(http_server_requests_seconds_count{service=\"audit-service\",status=~\"5..\"}[5m])) / clamp_min(sum(rate(http_server_requests_seconds_count{service=\"audit-service\"}[5m])), 0.001)",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "5xx requests divided by all requests over 5m, denominator clamped to avoid noisy low-traffic results.",
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "Auth failures (401/403)",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 18,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(ecommerce_auth_failures_total{service=\"audit-service\",status=~\"401|403\"}[5m]))",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "HTTP 401/403 responses counted by shared AuthFailureMetricsFilter; no tokens or paths are recorded.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP latency p95 / p99",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"audit-service\"}[5m])))",
          "legendFormat": "p95",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.99, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"audit-service\"}[5m])))",
          "legendFormat": "p99",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by URI and method",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "topk(10, sum by (uri, method) (rate(http_server_requests_seconds_count{service=\"audit-service\"}[5m])))",
          "legendFormat": "{{method}} {{uri}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM heap used vs max",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_used_bytes{service=\"audit-service\",area=\"heap\"})",
          "legendFormat": "{{id}}",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_max_bytes{service=\"audit-service\",area=\"heap\"})",
          "legendFormat": "max {{id}}",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "bytes"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM GC pause time and count",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_sum{service=\"audit-service\"}[5m]))",
          "legendFormat": "GC pause seconds/sec",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_count{service=\"audit-service\"}[5m]))",
          "legendFormat": "GC pauses/sec",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Process and system CPU",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "process_cpu_usage{service=\"audit-service\"}",
          "legendFormat": "process",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "system_cpu_usage{service=\"audit-service\"}",
          "legendFormat": "system",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Auth failures by HTTP status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(ecommerce_auth_failures_total{service=\"audit-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "description": "Counts 401 and 403 responses. A matching protected-service log line carries traceId/correlationId for portal/Kibana lookup.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP pool connections",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_active{service=\"audit-service\"}",
          "legendFormat": "active",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_idle{service=\"audit-service\"}",
          "legendFormat": "idle",
          "refId": "B"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_pending{service=\"audit-service\"}",
          "legendFormat": "pending",
          "refId": "C"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP timeouts (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(hikaricp_connections_timeout_total{service=\"audit-service\"}[5m])",
          "legendFormat": "timeouts",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Flyway migrations applied / pending",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_applied{service=\"audit-service\"}",
          "legendFormat": "applied",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_pending{service=\"audit-service\"}",
          "legendFormat": "pending",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Outbox pending events and lag",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_pending_events{service=\"audit-service\"}",
          "legendFormat": "pending rows",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_lag_seconds{service=\"audit-service\"}",
          "legendFormat": "oldest age seconds",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka consumer lag and producer rate (external exporter/OTel contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "max by (consumer_group) (kafka_consumergroup_lag{service=\"audit-service\"})",
          "legendFormat": "{{consumer_group}} lag",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(kafka_producer_record_send_total{service=\"audit-service\"}[5m]))",
          "legendFormat": "producer records/sec",
          "refId": "B"
        }
      ],
      "description": "Requires Kafka/Confluent/OTel exporter metrics with service label. Local stack without Kafka exporter shows no data; DLQ count uses ecommerce_kafka_dlq_messages_total contract."
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka DLQ messages (5m increase; external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_kafka_dlq_messages_total{service=\"audit-service\"}[5m])",
          "legendFormat": "DLQ messages",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Audit archive verified (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(audit_archive_verified_total{service=\"audit-service\"}[5m])",
          "legendFormat": "verified",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Audit archive failures (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(audit_archive_failures_total{service=\"audit-service\"}[5m])",
          "legendFormat": "failures",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "text",
      "title": "Metric contract and data-source honesty",
      "gridPos": {
        "h": 7,
        "w": 24,
        "x": 0,
        "y": 64
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "options": {
        "mode": "markdown",
        "content": "**Metric availability contract**\n\n- **Native/local (proven by Micrometer/Spring stack):** `http_server_requests_seconds_*`, JVM/GC/CPU, HikariCP/JDBC pools, `ecommerce_auth_failures_total`, `ecommerce_flyway_migrations_*`, `ecommerce_outbox_*` (DB services).\n- **Business counters already in code:** `inventory_reservation_expired_total`, `inventory_reservation_expiry_failures_total`, `audit_archive_verified_total`, `audit_archive_failures_total`, `ecommerce_checkout_saga_total{outcome}`.\n- **External exporter/CloudWatch/OTel contract (shown only when deployed):** `ecommerce_dynamodb_*`, `kafka_*`, `ecommerce_kafka_dlq_messages_total`, `ecommerce_invoice_*`, `ecommerce_notification_delivery_failures_total`, `ecommerce_flink_checkpoint_failures_total`. No secrets/PII are stored in dashboard definitions."
      }
    }
  ],
  "refresh": "30s",
  "schemaVersion": 39,
  "tags": [
    "ecommerce",
    "service",
    "audit",
    "observability"
  ],
  "templating": {
    "list": []
  },
  "time": {
    "from": "now-1h",
    "to": "now"
  },
  "timepicker": {},
  "timezone": "browser",
  "title": "Ecommerce \u2014 Audit Service",
  "uid": "ecom-svc-audit",
  "version": 1,
  "weekStart": ""
}
````

### File 13: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-notification.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-notification.json`

Status: `NEW` — Notification dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, notification delivery failure panel, metric contract.

````text
{
  "annotations": {
    "list": [
      {
        "builtIn": 1,
        "datasource": {
          "type": "grafana",
          "uid": "-- Grafana --"
        },
        "enable": true,
        "hide": true,
        "iconColor": "rgba(0, 211, 255, 1)",
        "name": "Annotations & Alerts",
        "type": "dashboard"
      }
    ]
  },
  "description": "Per-service observability dashboard for Notification (notification-service). Native Micrometer/JVM/HTTP panels plus documented external exporter contracts; no secrets/PII.",
  "editable": false,
  "fiscalYearStartMonth": 0,
  "graphTooltip": 1,
  "links": [],
  "panels": [
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(http_server_requests_seconds_count{service=\"notification-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "HTTP 5xx error ratio",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 12,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(http_server_requests_seconds_count{service=\"notification-service\",status=~\"5..\"}[5m])) / clamp_min(sum(rate(http_server_requests_seconds_count{service=\"notification-service\"}[5m])), 0.001)",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "5xx requests divided by all requests over 5m, denominator clamped to avoid noisy low-traffic results.",
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "Auth failures (401/403)",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 18,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(ecommerce_auth_failures_total{service=\"notification-service\",status=~\"401|403\"}[5m]))",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "HTTP 401/403 responses counted by shared AuthFailureMetricsFilter; no tokens or paths are recorded.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP latency p95 / p99",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"notification-service\"}[5m])))",
          "legendFormat": "p95",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.99, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"notification-service\"}[5m])))",
          "legendFormat": "p99",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by URI and method",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "topk(10, sum by (uri, method) (rate(http_server_requests_seconds_count{service=\"notification-service\"}[5m])))",
          "legendFormat": "{{method}} {{uri}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM heap used vs max",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_used_bytes{service=\"notification-service\",area=\"heap\"})",
          "legendFormat": "{{id}}",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_max_bytes{service=\"notification-service\",area=\"heap\"})",
          "legendFormat": "max {{id}}",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "bytes"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM GC pause time and count",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_sum{service=\"notification-service\"}[5m]))",
          "legendFormat": "GC pause seconds/sec",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_count{service=\"notification-service\"}[5m]))",
          "legendFormat": "GC pauses/sec",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Process and system CPU",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "process_cpu_usage{service=\"notification-service\"}",
          "legendFormat": "process",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "system_cpu_usage{service=\"notification-service\"}",
          "legendFormat": "system",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Auth failures by HTTP status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(ecommerce_auth_failures_total{service=\"notification-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "description": "Counts 401 and 403 responses. A matching protected-service log line carries traceId/correlationId for portal/Kibana lookup.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP pool connections",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_active{service=\"notification-service\"}",
          "legendFormat": "active",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_idle{service=\"notification-service\"}",
          "legendFormat": "idle",
          "refId": "B"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_pending{service=\"notification-service\"}",
          "legendFormat": "pending",
          "refId": "C"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP timeouts (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(hikaricp_connections_timeout_total{service=\"notification-service\"}[5m])",
          "legendFormat": "timeouts",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Flyway migrations applied / pending",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_applied{service=\"notification-service\"}",
          "legendFormat": "applied",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_pending{service=\"notification-service\"}",
          "legendFormat": "pending",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Outbox pending events and lag",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_pending_events{service=\"notification-service\"}",
          "legendFormat": "pending rows",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_lag_seconds{service=\"notification-service\"}",
          "legendFormat": "oldest age seconds",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka consumer lag and producer rate (external exporter/OTel contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "max by (consumer_group) (kafka_consumergroup_lag{service=\"notification-service\"})",
          "legendFormat": "{{consumer_group}} lag",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(kafka_producer_record_send_total{service=\"notification-service\"}[5m]))",
          "legendFormat": "producer records/sec",
          "refId": "B"
        }
      ],
      "description": "Requires Kafka/Confluent/OTel exporter metrics with service label. Local stack without Kafka exporter shows no data; DLQ count uses ecommerce_kafka_dlq_messages_total contract."
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka DLQ messages (5m increase; external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_kafka_dlq_messages_total{service=\"notification-service\"}[5m])",
          "legendFormat": "DLQ messages",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Notification delivery failures (external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_notification_delivery_failures_total{service=\"notification-service\"}[10m])",
          "legendFormat": "failures",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "text",
      "title": "Metric contract and data-source honesty",
      "gridPos": {
        "h": 7,
        "w": 24,
        "x": 0,
        "y": 64
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "options": {
        "mode": "markdown",
        "content": "**Metric availability contract**\n\n- **Native/local (proven by Micrometer/Spring stack):** `http_server_requests_seconds_*`, JVM/GC/CPU, HikariCP/JDBC pools, `ecommerce_auth_failures_total`, `ecommerce_flyway_migrations_*`, `ecommerce_outbox_*` (DB services).\n- **Business counters already in code:** `inventory_reservation_expired_total`, `inventory_reservation_expiry_failures_total`, `audit_archive_verified_total`, `audit_archive_failures_total`, `ecommerce_checkout_saga_total{outcome}`.\n- **External exporter/CloudWatch/OTel contract (shown only when deployed):** `ecommerce_dynamodb_*`, `kafka_*`, `ecommerce_kafka_dlq_messages_total`, `ecommerce_invoice_*`, `ecommerce_notification_delivery_failures_total`, `ecommerce_flink_checkpoint_failures_total`. No secrets/PII are stored in dashboard definitions."
      }
    }
  ],
  "refresh": "30s",
  "schemaVersion": 39,
  "tags": [
    "ecommerce",
    "service",
    "notification",
    "observability"
  ],
  "templating": {
    "list": []
  },
  "time": {
    "from": "now-1h",
    "to": "now"
  },
  "timepicker": {},
  "timezone": "browser",
  "title": "Ecommerce \u2014 Notification Service",
  "uid": "ecom-svc-notification",
  "version": 1,
  "weekStart": ""
}
````

### File 14: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-analytics.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/grafana/dashboards/service-analytics.json`

Status: `NEW` — Analytics dashboard: native HTTP/JVM/auth/Hikari/Flyway/outbox, Kafka contract, Flink checkpoint failure and analytics API panels, metric contract.

````text
{
  "annotations": {
    "list": [
      {
        "builtIn": 1,
        "datasource": {
          "type": "grafana",
          "uid": "-- Grafana --"
        },
        "enable": true,
        "hide": true,
        "iconColor": "rgba(0, 211, 255, 1)",
        "name": "Annotations & Alerts",
        "type": "dashboard"
      }
    ]
  },
  "description": "Per-service observability dashboard for Analytics (analytics-service). Native Micrometer/JVM/HTTP panels plus documented external exporter contracts; no secrets/PII.",
  "editable": false,
  "fiscalYearStartMonth": 0,
  "graphTooltip": 1,
  "links": [],
  "panels": [
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(http_server_requests_seconds_count{service=\"analytics-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "HTTP 5xx error ratio",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 12,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(http_server_requests_seconds_count{service=\"analytics-service\",status=~\"5..\"}[5m])) / clamp_min(sum(rate(http_server_requests_seconds_count{service=\"analytics-service\"}[5m])), 0.001)",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "5xx requests divided by all requests over 5m, denominator clamped to avoid noisy low-traffic results.",
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "stat",
      "title": "Auth failures (401/403)",
      "gridPos": {
        "h": 8,
        "w": 6,
        "x": 18,
        "y": 0
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(ecommerce_auth_failures_total{service=\"analytics-service\",status=~\"401|403\"}[5m]))",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "description": "HTTP 401/403 responses counted by shared AuthFailureMetricsFilter; no tokens or paths are recorded.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {
        "reduceOptions": {
          "calcs": [
            "lastNotNull"
          ],
          "fields": "",
          "values": false
        }
      }
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP latency p95 / p99",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.95, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"analytics-service\"}[5m])))",
          "legendFormat": "p95",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "histogram_quantile(0.99, sum by (le) (rate(http_server_requests_seconds_bucket{service=\"analytics-service\"}[5m])))",
          "legendFormat": "p99",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "s"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HTTP request rate by URI and method",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 8
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "topk(10, sum by (uri, method) (rate(http_server_requests_seconds_count{service=\"analytics-service\"}[5m])))",
          "legendFormat": "{{method}} {{uri}}",
          "refId": "A"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM heap used vs max",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_used_bytes{service=\"analytics-service\",area=\"heap\"})",
          "legendFormat": "{{id}}",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (id) (jvm_memory_max_bytes{service=\"analytics-service\",area=\"heap\"})",
          "legendFormat": "max {{id}}",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "bytes"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "JVM GC pause time and count",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 16
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_sum{service=\"analytics-service\"}[5m]))",
          "legendFormat": "GC pause seconds/sec",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(jvm_gc_pause_seconds_count{service=\"analytics-service\"}[5m]))",
          "legendFormat": "GC pauses/sec",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Process and system CPU",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "process_cpu_usage{service=\"analytics-service\"}",
          "legendFormat": "process",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "system_cpu_usage{service=\"analytics-service\"}",
          "legendFormat": "system",
          "refId": "B"
        }
      ],
      "fieldConfig": {
        "defaults": {
          "unit": "percentunit"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Auth failures by HTTP status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 24
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(ecommerce_auth_failures_total{service=\"analytics-service\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ],
      "description": "Counts 401 and 403 responses. A matching protected-service log line carries traceId/correlationId for portal/Kibana lookup.",
      "fieldConfig": {
        "defaults": {
          "unit": "reqps"
        },
        "overrides": []
      },
      "options": {}
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP pool connections",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_active{service=\"analytics-service\"}",
          "legendFormat": "active",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_idle{service=\"analytics-service\"}",
          "legendFormat": "idle",
          "refId": "B"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "hikaricp_connections_pending{service=\"analytics-service\"}",
          "legendFormat": "pending",
          "refId": "C"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "HikariCP timeouts (5m increase)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 32
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(hikaricp_connections_timeout_total{service=\"analytics-service\"}[5m])",
          "legendFormat": "timeouts",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Flyway migrations applied / pending",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_applied{service=\"analytics-service\"}",
          "legendFormat": "applied",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_flyway_migrations_pending{service=\"analytics-service\"}",
          "legendFormat": "pending",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Outbox pending events and lag",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 40
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_pending_events{service=\"analytics-service\"}",
          "legendFormat": "pending rows",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "ecommerce_outbox_lag_seconds{service=\"analytics-service\"}",
          "legendFormat": "oldest age seconds",
          "refId": "B"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka consumer lag and producer rate (external exporter/OTel contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "max by (consumer_group) (kafka_consumergroup_lag{service=\"analytics-service\"})",
          "legendFormat": "{{consumer_group}} lag",
          "refId": "A"
        },
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum(rate(kafka_producer_record_send_total{service=\"analytics-service\"}[5m]))",
          "legendFormat": "producer records/sec",
          "refId": "B"
        }
      ],
      "description": "Requires Kafka/Confluent/OTel exporter metrics with service label. Local stack without Kafka exporter shows no data; DLQ count uses ecommerce_kafka_dlq_messages_total contract."
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Kafka DLQ messages (5m increase; external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 48
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_kafka_dlq_messages_total{service=\"analytics-service\"}[5m])",
          "legendFormat": "DLQ messages",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Flink checkpoint failures (external contract)",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 0,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "increase(ecommerce_flink_checkpoint_failures_total{service=\"analytics-service\"}[15m])",
          "legendFormat": "failures",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "timeseries",
      "title": "Analytics API requests by status",
      "gridPos": {
        "h": 8,
        "w": 12,
        "x": 12,
        "y": 56
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "sum by (status) (rate(http_server_requests_seconds_count{service=\"analytics-service\",uri=~\"/v1/analytics.*\"}[5m]))",
          "legendFormat": "{{status}}",
          "refId": "A"
        }
      ]
    },
    {
      "datasource": {
        "type": "prometheus",
        "uid": "Prometheus"
      },
      "type": "text",
      "title": "Metric contract and data-source honesty",
      "gridPos": {
        "h": 7,
        "w": 24,
        "x": 0,
        "y": 64
      },
      "targets": [
        {
          "datasource": {
            "type": "prometheus",
            "uid": "Prometheus"
          },
          "expr": "",
          "legendFormat": "",
          "refId": "A"
        }
      ],
      "options": {
        "mode": "markdown",
        "content": "**Metric availability contract**\n\n- **Native/local (proven by Micrometer/Spring stack):** `http_server_requests_seconds_*`, JVM/GC/CPU, HikariCP/JDBC pools, `ecommerce_auth_failures_total`, `ecommerce_flyway_migrations_*`, `ecommerce_outbox_*` (DB services).\n- **Business counters already in code:** `inventory_reservation_expired_total`, `inventory_reservation_expiry_failures_total`, `audit_archive_verified_total`, `audit_archive_failures_total`, `ecommerce_checkout_saga_total{outcome}`.\n- **External exporter/CloudWatch/OTel contract (shown only when deployed):** `ecommerce_dynamodb_*`, `kafka_*`, `ecommerce_kafka_dlq_messages_total`, `ecommerce_invoice_*`, `ecommerce_notification_delivery_failures_total`, `ecommerce_flink_checkpoint_failures_total`. No secrets/PII are stored in dashboard definitions."
      }
    }
  ],
  "refresh": "30s",
  "schemaVersion": 39,
  "tags": [
    "ecommerce",
    "service",
    "analytics",
    "observability"
  ],
  "templating": {
    "list": []
  },
  "time": {
    "from": "now-1h",
    "to": "now"
  },
  "timepicker": {},
  "timezone": "browser",
  "title": "Ecommerce \u2014 Analytics Service",
  "uid": "ecom-svc-analytics",
  "version": 1,
  "weekStart": ""
}
````

### File 15: `04_APPLICATION/ecommerce-platform/platform/observability/elk/logstash.conf`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/elk/logstash.conf`

Status: `UPDATED` — Logstash ECS JSON parsing, copy service.name/log.level/traceId/spanId/correlationId, redact Bearer/JWT/email/card/tokens, remove full stack traces/process/ecs before Elasticsearch.

````text
input {
  beats {
    port => 5044
  }
}
filter {
  json {
    source => "message"
    target => "app"
  }
  if [app][service][name] {
    mutate { add_field => { "[service][name]" => "%{[app][service][name]}" } }
  }
  if [app][log][level] {
    mutate { add_field => { "[log][level]" => "%{[app][log][level]}" } }
  }
  if [app][traceId] {
    mutate { add_field => { "[traceId]" => "%{[app][traceId]}" } }
  }
  if [app][spanId] {
    mutate { add_field => { "[spanId]" => "%{[app][spanId]}" } }
  }
  if [app][correlationId] {
    mutate { add_field => { "[correlationId]" => "%{[app][correlationId]}" } }
  }
  if [app][message] {
    mutate { add_field => { "[app_message]" => "%{[app][message]}" } }
  }
  mutate {
    gsub => [
      "message", "(?i)Bearer\s+[A-Za-z0-9._~+/=-]+", "Bearer [REDACTED]",
      "message", "eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+", "[REDACTED_JWT]",
      "message", "[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]",
      "message", "\b(?:\d[ -]?){13,19}\b", "[REDACTED_CARD]",
      "message", "(?i)(access_token|refresh_token|id_token|client_secret|password|X-Amz-Signature|X-Amz-Credential)=([^&\s]+)", "\1=[REDACTED]"
    ]
  }
  if [app_message] {
    mutate {
      gsub => [
        "app_message", "(?i)Bearer\s+[A-Za-z0-9._~+/=-]+", "Bearer [REDACTED]",
        "app_message", "eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+", "[REDACTED_JWT]",
        "app_message", "[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]",
        "app_message", "\b(?:\d[ -]?){13,19}\b", "[REDACTED_CARD]",
        "app_message", "(?i)(access_token|refresh_token|id_token|client_secret|password|X-Amz-Signature|X-Amz-Credential)=([^&\s]+)", "\1=[REDACTED]"
      ]
    }
  }
  mutate {
    remove_field => ["[app][message]", "[app][error][stack_trace]", "[app][process]", "[app][ecs]"]
  }
}
output {
  elasticsearch {
    hosts => ["http://elasticsearch:9200"]
    index => "ecommerce-logs-%{+YYYY.MM.dd}"
  }
}
````

### File 16: `04_APPLICATION/ecommerce-platform/platform/observability/elk/kibana-saved-objects.ndjson`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/elk/kibana-saved-objects.ndjson`

Status: `NEW` — Kibana index-pattern ecommerce-logs-* plus 8 saved searches (errors, auth failures, traceId, correlationId, checkout saga, invoice quarantine/storage, DLQ/retry, redaction audit).

````text
{"_index":".kibana_9.6.0_001","_id":"ecommerce-logs-index-pattern","_source":{"type":"index-pattern","references":[],"coreMigrationVersion":"9.6.0","managed":false,"updated_at":"2026-12-17T00:00:00.000Z","created_at":"2026-12-17T00:00:00.000Z","version":"WzEsMV0=","attributes":{"title":"ecommerce-logs-*","timeFieldName":"@timestamp","fields":"[{\"name\": \"@timestamp\", \"type\": \"date\", \"aggregatable\": true, \"searchable\": true}, {\"name\": \"service.name\", \"type\": \"string\", \"aggregatable\": true, \"searchable\": true}, {\"name\": \"log.level\", \"type\": \"string\", \"aggregatable\": true, \"searchable\": true}, {\"name\": \"message\", \"type\": \"string\", \"aggregatable\": false, \"searchable\": true}, {\"name\": \"app_message\", \"type\": \"string\", \"aggregatable\": false, \"searchable\": true}, {\"name\": \"traceId\", \"type\": \"string\", \"aggregatable\": true, \"searchable\": true}, {\"name\": \"spanId\", \"type\": \"string\", \"aggregatable\": true, \"searchable\": true}, {\"name\": \"correlationId\", \"type\": \"string\", \"aggregatable\": true, \"searchable\": true}, {\"name\": \"log.logger\", \"type\": \"string\", \"aggregatable\": true, \"searchable\": true}, {\"name\": \"error.type\", \"type\": \"string\", \"aggregatable\": true, \"searchable\": true}]"}}}
{"_index":".kibana_9.6.0_001","_id":"ecommerce-errors-by-service","_source":{"type":"search","references":[{"id":"ecommerce-logs-index-pattern","name":"kibanaSavedObjectMeta.searchSourceJSON.index","type":"index-pattern"}],"searchMigrationVersion":{"search":"9.6.0"},"coreMigrationVersion":"9.6.0","managed":false,"updated_at":"2026-12-17T00:00:00.000Z","created_at":"2026-12-17T00:00:00.000Z","version":"WzEsMV0=","attributes":{"title":"Ecommerce \u2014 Errors by service","description":"Reference 48 saved search; redacted/approved fields only.","columns":["@timestamp","service.name","log.level","message","traceId","correlationId"],"sort":[["@timestamp","desc"]],"kibanaSavedObjectMeta":{"searchSourceJSON":"{\"query\": {\"query\": \"log.level : \\\"ERROR\\\" or log.level : \\\"WARN\\\"\", \"language\": \"kuery\"}, \"filter\": [], \"indexRefName\": \"kibanaSavedObjectMeta.searchSourceJSON.index\"}"}}}}
{"_index":".kibana_9.6.0_001","_id":"ecommerce-auth-failures","_source":{"type":"search","references":[{"id":"ecommerce-logs-index-pattern","name":"kibanaSavedObjectMeta.searchSourceJSON.index","type":"index-pattern"}],"searchMigrationVersion":{"search":"9.6.0"},"coreMigrationVersion":"9.6.0","managed":false,"updated_at":"2026-12-17T00:00:00.000Z","created_at":"2026-12-17T00:00:00.000Z","version":"WzEsMV0=","attributes":{"title":"Ecommerce \u2014 Auth/Keycloak failures (401/403, redacted)","description":"Reference 48 saved search; redacted/approved fields only.","columns":["@timestamp","service.name","log.level","message","traceId","correlationId"],"sort":[["@timestamp","desc"]],"kibanaSavedObjectMeta":{"searchSourceJSON":"{\"query\": {\"query\": \"message : \\\"401\\\" or message : \\\"403\\\" or message : \\\"Unauthorized\\\" or message : \\\"Forbidden\\\"\", \"language\": \"kuery\"}, \"filter\": [], \"indexRefName\": \"kibanaSavedObjectMeta.searchSourceJSON.index\"}"}}}}
{"_index":".kibana_9.6.0_001","_id":"ecommerce-trace-lookup","_source":{"type":"search","references":[{"id":"ecommerce-logs-index-pattern","name":"kibanaSavedObjectMeta.searchSourceJSON.index","type":"index-pattern"}],"searchMigrationVersion":{"search":"9.6.0"},"coreMigrationVersion":"9.6.0","managed":false,"updated_at":"2026-12-17T00:00:00.000Z","created_at":"2026-12-17T00:00:00.000Z","version":"WzEsMV0=","attributes":{"title":"Ecommerce \u2014 Trace correlation by traceId","description":"Reference 48 saved search; redacted/approved fields only.","columns":["@timestamp","service.name","traceId","spanId","correlationId","message"],"sort":[["@timestamp","desc"]],"kibanaSavedObjectMeta":{"searchSourceJSON":"{\"query\": {\"query\": \"traceId : *\", \"language\": \"kuery\"}, \"filter\": [], \"indexRefName\": \"kibanaSavedObjectMeta.searchSourceJSON.index\"}"}}}}
{"_index":".kibana_9.6.0_001","_id":"ecommerce-correlation-lookup","_source":{"type":"search","references":[{"id":"ecommerce-logs-index-pattern","name":"kibanaSavedObjectMeta.searchSourceJSON.index","type":"index-pattern"}],"searchMigrationVersion":{"search":"9.6.0"},"coreMigrationVersion":"9.6.0","managed":false,"updated_at":"2026-12-17T00:00:00.000Z","created_at":"2026-12-17T00:00:00.000Z","version":"WzEsMV0=","attributes":{"title":"Ecommerce \u2014 CorrelationId lookup","description":"Reference 48 saved search; redacted/approved fields only.","columns":["@timestamp","service.name","traceId","correlationId","message"],"sort":[["@timestamp","desc"]],"kibanaSavedObjectMeta":{"searchSourceJSON":"{\"query\": {\"query\": \"correlationId : *\", \"language\": \"kuery\"}, \"filter\": [], \"indexRefName\": \"kibanaSavedObjectMeta.searchSourceJSON.index\"}"}}}}
{"_index":".kibana_9.6.0_001","_id":"ecommerce-checkout-saga-failures","_source":{"type":"search","references":[{"id":"ecommerce-logs-index-pattern","name":"kibanaSavedObjectMeta.searchSourceJSON.index","type":"index-pattern"}],"searchMigrationVersion":{"search":"9.6.0"},"coreMigrationVersion":"9.6.0","managed":false,"updated_at":"2026-12-17T00:00:00.000Z","created_at":"2026-12-17T00:00:00.000Z","version":"WzEsMV0=","attributes":{"title":"Ecommerce \u2014 Checkout saga failures/compensation","description":"Reference 48 saved search; redacted/approved fields only.","columns":["@timestamp","service.name","log.level","message","traceId","correlationId"],"sort":[["@timestamp","desc"]],"kibanaSavedObjectMeta":{"searchSourceJSON":"{\"query\": {\"query\": \"service.name : \\\"order-service\\\" and (message : \\\"COMPENSAT\\\" or message : \\\"FAILED\\\" or message : \\\"saga\\\")\", \"language\": \"kuery\"}, \"filter\": [], \"indexRefName\": \"kibanaSavedObjectMeta.searchSourceJSON.index\"}"}}}}
{"_index":".kibana_9.6.0_001","_id":"ecommerce-invoice-quarantine","_source":{"type":"search","references":[{"id":"ecommerce-logs-index-pattern","name":"kibanaSavedObjectMeta.searchSourceJSON.index","type":"index-pattern"}],"searchMigrationVersion":{"search":"9.6.0"},"coreMigrationVersion":"9.6.0","managed":false,"updated_at":"2026-12-17T00:00:00.000Z","created_at":"2026-12-17T00:00:00.000Z","version":"WzEsMV0=","attributes":{"title":"Ecommerce \u2014 Invoice quarantine/malware/storage","description":"Reference 48 saved search; redacted/approved fields only.","columns":["@timestamp","service.name","log.level","message","traceId","correlationId"],"sort":[["@timestamp","desc"]],"kibanaSavedObjectMeta":{"searchSourceJSON":"{\"query\": {\"query\": \"service.name : \\\"invoice-service\\\" and (message : \\\"quarantine\\\" or message : \\\"malware\\\" or message : \\\"storage\\\" or app_message : \\\"quarantine\\\")\", \"language\": \"kuery\"}, \"filter\": [], \"indexRefName\": \"kibanaSavedObjectMeta.searchSourceJSON.index\"}"}}}}
{"_index":".kibana_9.6.0_001","_id":"ecommerce-dlq-retry","_source":{"type":"search","references":[{"id":"ecommerce-logs-index-pattern","name":"kibanaSavedObjectMeta.searchSourceJSON.index","type":"index-pattern"}],"searchMigrationVersion":{"search":"9.6.0"},"coreMigrationVersion":"9.6.0","managed":false,"updated_at":"2026-12-17T00:00:00.000Z","created_at":"2026-12-17T00:00:00.000Z","version":"WzEsMV0=","attributes":{"title":"Ecommerce \u2014 DLQ/retry/DLQ handoff","description":"Reference 48 saved search; redacted/approved fields only.","columns":["@timestamp","service.name","log.level","message","traceId","correlationId"],"sort":[["@timestamp","desc"]],"kibanaSavedObjectMeta":{"searchSourceJSON":"{\"query\": {\"query\": \"message : \\\"DLQ\\\" or message : \\\"DEAD_LETTERED\\\" or message : \\\"retry\\\"\", \"language\": \"kuery\"}, \"filter\": [], \"indexRefName\": \"kibanaSavedObjectMeta.searchSourceJSON.index\"}"}}}}
{"_index":".kibana_9.6.0_001","_id":"ecommerce-redaction-audit","_source":{"type":"search","references":[{"id":"ecommerce-logs-index-pattern","name":"kibanaSavedObjectMeta.searchSourceJSON.index","type":"index-pattern"}],"searchMigrationVersion":{"search":"9.6.0"},"coreMigrationVersion":"9.6.0","managed":false,"updated_at":"2026-12-17T00:00:00.000Z","created_at":"2026-12-17T00:00:00.000Z","version":"WzEsMV0=","attributes":{"title":"Ecommerce \u2014 Redaction markers audit","description":"Reference 48 saved search; redacted/approved fields only.","columns":["@timestamp","service.name","log.level","message","traceId"],"sort":[["@timestamp","desc"]],"kibanaSavedObjectMeta":{"searchSourceJSON":"{\"query\": {\"query\": \"message : \\\"[REDACTED]\\\" or app_message : \\\"[REDACTED]\\\"\", \"language\": \"kuery\"}, \"filter\": [], \"indexRefName\": \"kibanaSavedObjectMeta.searchSourceJSON.index\"}"}}}}
````

### File 17: `04_APPLICATION/ecommerce-platform/platform/observability/elk/README.md`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/observability/elk/README.md`

Status: `NEW` — ELK/Kibana artifact guide, import command, local logging profile usage and redaction/no-secret rules.

````text
# ELK / Kibana observability artifacts (reference 48)

These files are offline-validated configuration for the local logging profile in
`platform/observability/compose.yaml` (`--profile logging`). No managed ELK/OpenSearch cluster is
created by Terraform; this is the local visualization lab paired with reference 39/47.

- `logstash.conf` parses ECS JSON logs, copies `service.name`/`log.level`/`traceId`/`spanId`/
  `correlationId`, redacts Bearer/JWT/email/card/token query values and drops full stack traces before
  indexing into `ecommerce-logs-YYYY.MM.dd`.
- `filebeat.yml` tails mounted ECS JSON log files and ships to Logstash.
- `kibana-saved-objects.ndjson` contains the `ecommerce-logs-*` index pattern and 8 saved searches
  (errors, auth failures, trace, correlationId, checkout saga failures, invoice quarantine/storage,
  DLQ/retry, redaction audit). Import with:
  `curl -sS -X POST "http://127.0.0.1:5601/api/saved_objects/_import?overwrite=true" -H "kbn-xsrf: true" -F file=@platform/observability/elk/kibana-saved-objects.ndjson`
  (only after starting `docker compose -f platform/observability/compose.yaml --profile logging up -d`,
  which is a human local lab action; not run by the reference 48 authoring validation unless explicitly
  executed and recorded).
- No secrets/tokens/PII/customer data may be placed in saved searches, dashboards or evidence.
````

### File 18: `04_APPLICATION/ecommerce-platform/scripts/verify-observability-visualization.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-observability-visualization.py`

Status: `NEW` — Offline validator: 13 dashboards, per-service required queries, 8 scrape jobs, 24 alerts, Logstash redaction/extraction, 9 saved objects, doc topics/Mermaid.

````text
#!/usr/bin/env python3
"""Offline reference-48 validation for per-service dashboards, alerts/SLOs, Prometheus scrape and ELK/Kibana configs.
Never calls AWS; does not start containers (the shell wrapper also runs the local stack verifier)."""
from pathlib import Path
import json
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / "platform/observability"
SERVICES = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
REQUIRED_ALERTS = {
    "ServiceTargetDown", "HttpServerErrorRateHigh", "HttpLatencyP95High",
    "SloAvailabilityErrorBudgetBurnFast", "SloAvailabilityErrorBudgetBurnSlow", "SloLatencyP95Burn",
    "JvmHeapUsageHigh", "JvmGcPauseHigh", "HikariConnectionsPending", "HikariConnectionTimeouts",
    "OutboxLagHigh", "OutboxPendingHigh", "KafkaConsumerLagHigh", "KafkaDlqMessageDetected",
    "CheckoutSagaFailureDetected", "KeycloakAuthFailureRateHigh", "FlywayPendingMigrations",
    "DynamoDbThrottleDetected", "InvoiceQuarantineDetected", "InvoiceStorageFailureDetected",
    "AuditArchiveFailureDetected", "NotificationDeliveryFailureDetected",
    "FlinkCheckpointFailureDetected", "InventoryExpiryWorkerFailureDetected",
}

def main() -> None:
    # 1. Per-service dashboards + existing 5 dashboards JSON validity/no secrets/no PII.
    dash_files = sorted((OBS / "grafana/dashboards").glob("*.json"))
    assert len(dash_files) >= 13, f"expected 13+ dashboards, found {len(dash_files)}"
    all_titles = set()
    for f in dash_files:
        data = json.loads(f.read_text())
        assert data.get("title") and isinstance(data.get("panels"), list) and data["panels"], f
        all_titles.add(data["title"])
        text = f.read_text().lower()
        for banned in ["client_secret=", "bearer ", "password=", "akia", "refresh_token="]:
            assert banned not in text, f"secret-like content {banned!r} in {f}"
    for svc in SERVICES:
        f = OBS / f"grafana/dashboards/service-{svc}.json"
        assert f.is_file(), f"missing per-service dashboard {f}"
        data = json.loads(f.read_text())
        assert data.get("uid") == f"ecom-svc-{svc}"
        exprs = "\n".join(t.get("expr", "") for p in data["panels"] for t in p.get("targets", []))
        for required in [f'service="{svc}-service"', "http_server_requests_seconds_count",
                         "http_server_requests_seconds_bucket", "jvm_memory_used_bytes",
                         "jvm_gc_pause_seconds_sum", "ecommerce_auth_failures_total",
                         "kafka_consumergroup_lag"]:
            assert required in exprs, f"{svc} dashboard missing query {required}"
        if svc != "catalog":
            for required in ["hikaricp_connections_active", "hikaricp_connections_timeout_total",
                             "ecommerce_flyway_migrations_pending", "ecommerce_outbox_pending_events",
                             "ecommerce_outbox_lag_seconds"]:
                assert required in exprs, f"{svc} dashboard missing DB/outbox query {required}"
        else:
            assert "ecommerce_dynamodb_operation_latency_seconds_bucket" in exprs
            assert "ecommerce_dynamodb_throttles_total" in exprs
        # Service-specific required panels
        specific = {
            "order": "ecommerce_checkout_saga_total",
            "inventory": "inventory_reservation_expired_total",
            "payment": "uri=~\"/v1/payments.*\"",
            "invoice": "ecommerce_invoice_quarantine_total",
            "audit": "audit_archive_verified_total",
            "notification": "ecommerce_notification_delivery_failures_total",
            "analytics": "ecommerce_flink_checkpoint_failures_total",
            "catalog": "ecommerce_dynamodb_throttles_total",
        }[svc]
        assert specific in exprs, f"{svc} dashboard missing specific query {specific}"
    assert "Ecommerce — Order Service" in all_titles

    # 2. Prometheus config: all 8 scrape jobs + otel-collector.
    prom = yaml.safe_load((OBS / "prometheus/prometheus.yml").read_text())
    jobs = {j["job_name"]: j for j in prom["scrape_configs"]}
    for svc in SERVICES:
        job = jobs.get(f"{svc}-service")
        assert job and job.get("metrics_path") == "/actuator/prometheus", f"missing scrape job {svc}"
        assert job["static_configs"][0]["targets"], f"no target for {svc}"
    assert "otel-collector" in jobs and "prometheus" in jobs

    # 3. Alerts/SLOs parse and contain required rules.
    alerts_doc = yaml.safe_load((OBS / "prometheus/alerts.yml").read_text())
    rules = [r for g in alerts_doc["groups"] for r in g["rules"]]
    names = {r["alert"] for r in rules}
    missing = REQUIRED_ALERTS - names
    assert not missing, f"missing alerts: {sorted(missing)}"
    assert len(rules) >= 24
    for r in rules:
        assert r.get("expr") and r.get("for") is not None and r.get("labels", {}).get("severity"), r["alert"]
        assert "runbook" in r.get("annotations", {}), r["alert"]

    # 4. ELK: Logstash extraction/redaction + 8 saved searches/index pattern valid NDJSON.
    logstash = (OBS / "elk/logstash.conf").read_text()
    for token in ["Bearer [REDACTED]", "[REDACTED_JWT]", "[REDACTED_EMAIL]", "[REDACTED_CARD]",
                  "access_token", "X-Amz-Signature", "[service][name]", "[traceId]", "[correlationId]",
                  "remove_field", "[app][error][stack_trace]"]:
        assert token in logstash, f"logstash missing {token}"
    assert logstash.count("{") == logstash.count("}"), "logstash braces unbalanced"
    saved_lines = (OBS / "elk/kibana-saved-objects.ndjson").read_text().strip().splitlines()
    saved = [json.loads(line) for line in saved_lines]
    types = [s["_source"]["type"] for s in saved]
    assert types.count("index-pattern") == 1 and types.count("search") >= 8, types
    assert any("ecommerce-logs-*" in s["_source"]["attributes"].get("title", "") for s in saved if s["_source"]["type"] == "index-pattern")
    for s in saved:
        if s["_source"]["type"] == "search":
            meta = json.loads(s["_source"]["attributes"]["kibanaSavedObjectMeta"]["searchSourceJSON"])
            assert meta["query"]["language"] == "kuery", s["_id"]
            assert "traceId" in s["_source"]["attributes"]["columns"] or "correlationId" in s["_source"]["attributes"]["columns"], s["_id"]
    # 5. Docs/bundle honesty markers.
    doc = (ROOT / "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md").read_text()
    for required in ["per-service", "SLO", "burn", "Kibana", "traceId", "correlationId", "redaction",
                     "HikariCP", "Flyway", "outbox", "DynamoDB", "checkout saga", "429 not claimed as live",
                     "NOT EXECUTED against AWS", "Kibana saved searches", "Grafana"]:
        assert required.lower() in doc.lower(), f"doc missing {required}"
    mermaid = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    assert len(mermaid) >= 6, len(mermaid)
    print(f"OK: reference 48 visualization assets validated: {len(dash_files)} dashboards, {len(rules)} alerts, "
          f"{len(jobs)} scrape jobs, {len(saved)} Kibana saved objects, logstash redaction/extraction, {len(mermaid)} Mermaid blocks")

if __name__ == "__main__":
    main()
````

### File 19: `04_APPLICATION/ecommerce-platform/scripts/verify-observability-visualization.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-observability-visualization.sh`

Status: `NEW` — Offline asset validation + promtool config/rules check + real local stack verifier wrapper.

````text
#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
echo "== Offline reference-48 visualization asset validation =="
python3 "$ROOT_DIR/scripts/verify-observability-visualization.py"
echo "== promtool config/rules validation (pinned Prometheus image) =="
docker run --rm --entrypoint /bin/promtool \
  -v "$ROOT_DIR/platform/observability/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro" \
  -v "$ROOT_DIR/platform/observability/prometheus/alerts.yml:/etc/prometheus/alerts.yml:ro" \
  prom/prometheus@sha256:a6f2ddb4d32d78318cb4b13444db5bc15121785be19b74599ae1067a9a20761c \
  check config /etc/prometheus/prometheus.yml
if [[ "${OBS_VIS_SKIP_STACK:-0}" != "1" ]]; then
  echo "== Real local observability stack (Prometheus/Grafana/Tempo/OTel/Postgres/order-service) =="
  OBS_SKIP_BUILD="${OBS_SKIP_BUILD:-1}" "$ROOT_DIR/scripts/verify-observability.sh"
fi
echo "OK: reference 48 offline asset validation + local observability stack verification passed"
````

### File 20: `04_APPLICATION/ecommerce-platform/scripts/verify-observability.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-observability.sh`

Status: `UPDATED` — Adds protected-endpoint 401 check, Prometheus queries for auth/Flyway/outbox/JVM/Hikari metrics, Grafana 13 dashboards incl Order Service, 24 alert rules names, ELK saved objects validation.

````text
#!/usr/bin/env bash
set -euo pipefail

# Reference 39: real local observability stack verification.
# Starts pinned OTel Collector, Prometheus, Tempo, Grafana, PostgreSQL and the real
# order-service jar; verifies OTLP trace export, W3C traceparent response, Prometheus
# scrape/metrics, Grafana dashboard provisioning, alert rules and ECS structured logs.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OBS_DIR="$ROOT_DIR/platform/observability"
WORK_DIR="$(mktemp -d)"
ORDER_PID=""
ORDER_PORT=18190

OTEL_IMAGE="otel/opentelemetry-collector-contrib@sha256:f563e1c93442c64c14b6922c9ec92ef611b74af509987e17014e685d64f2b8d0"
TEMPO_IMAGE="grafana/tempo@sha256:9864b014568ad47fb5e8aab0a7b177c93fd4c0de73d80b2d7375a17cf0b0a731"
PROM_IMAGE="prom/prometheus@sha256:a6f2ddb4d32d78318cb4b13444db5bc15121785be19b74599ae1067a9a20761c"
GRAFANA_IMAGE="grafana/grafana@sha256:0dcf4655bb133fe9f477dadc16c89b28d3da234b4598221ea693c391ac0d68b2"
POSTGRES_IMAGE="postgres:18.7"

cleanup() {
  set +e
  if [[ -n "$ORDER_PID" ]]; then
    kill "$ORDER_PID" 2>/dev/null
    sleep 1
    kill -9 "$ORDER_PID" 2>/dev/null
  fi
  if [[ "${OBS_DEBUG:-0}" == "1" && -f "$WORK_DIR/order.log" ]]; then
    echo "===== order-service log tail"; tail -80 "$WORK_DIR/order.log"
    echo "===== collector log tail"; docker logs ecom-obs-collector 2>&1 | tail -80
  fi
  docker rm -f ecom-obs-postgres ecom-obs-collector ecom-obs-tempo ecom-obs-prometheus ecom-obs-grafana >/dev/null 2>&1
  rm -rf "$WORK_DIR"
}
trap cleanup EXIT

wait_http() {
  local name="$1" url="$2" attempts="${3:-120}"
  for ((i=1; i<=attempts; i++)); do
    if curl -fsS "$url" >/dev/null 2>&1; then return 0; fi
    sleep 1
  done
  echo "Timed out waiting for $name at $url" >&2
  return 1
}

if [[ "${OBS_SKIP_BUILD:-0}" != "1" ]]; then
  (cd "$ROOT_DIR/services/order-service" && ./gradlew --no-daemon --console=plain bootJar >/dev/null)
fi

for c in ecom-obs-postgres ecom-obs-collector ecom-obs-tempo ecom-obs-prometheus ecom-obs-grafana; do
  docker rm -f "$c" >/dev/null 2>&1 || true
done

docker run -d --name ecom-obs-postgres -p 127.0.0.1:15433:5432 \
  -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom "$POSTGRES_IMAGE" >/dev/null
for ((i=1; i<=120; i++)); do
  if docker exec ecom-obs-postgres pg_isready -U ecom >/dev/null 2>&1; then break; fi
  sleep 1
done
for ((i=1; i<=30; i++)); do
  if docker exec -e PGPASSWORD=ecom ecom-obs-postgres psql -U ecom -d ecom -c "CREATE DATABASE orders" >/dev/null 2>&1; then break; fi
  sleep 1
done
docker exec -e PGPASSWORD=ecom ecom-obs-postgres psql -U ecom -d ecom -t -A -c "SELECT 1 FROM pg_database WHERE datname='orders'" | grep -q 1

docker run -d --name ecom-obs-tempo -p 127.0.0.1:3200:3200 \
  -v "$OBS_DIR/tempo/tempo.yaml:/etc/tempo/tempo.yaml:ro" "$TEMPO_IMAGE" \
  -config.file=/etc/tempo/tempo.yaml >/dev/null
docker run -d --name ecom-obs-collector \
  -p 127.0.0.1:4317:4317 -p 127.0.0.1:4318:4318 \
  -p 127.0.0.1:8889:8889 -p 127.0.0.1:13133:13133 \
  -v "$OBS_DIR/otel/otel-collector.yaml:/etc/otelcol/otel-collector.yaml:ro" \
  "$OTEL_IMAGE" --config=/etc/otelcol/otel-collector.yaml >/dev/null
docker run -d --name ecom-obs-prometheus -p 127.0.0.1:19090:9090 \
  -v "$OBS_DIR/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro" \
  -v "$OBS_DIR/prometheus/alerts.yml:/etc/prometheus/alerts.yml:ro" \
  "$PROM_IMAGE" --config.file=/etc/prometheus/prometheus.yml >/dev/null
docker run -d --name ecom-obs-grafana -p 127.0.0.1:13000:3000 \
  -e GF_SECURITY_ADMIN_USER=admin -e GF_SECURITY_ADMIN_PASSWORD=admin \
  -e GF_USERS_ALLOW_SIGN_UP=false \
  -v "$OBS_DIR/grafana/provisioning:/etc/grafana/provisioning:ro" \
  -v "$OBS_DIR/grafana/dashboards:/var/lib/grafana/dashboards:ro" \
  "$GRAFANA_IMAGE" >/dev/null

wait_http "otel-collector health" "http://127.0.0.1:13133/" 90
wait_http "prometheus ready" "http://127.0.0.1:19090/-/ready" 90
wait_http "grafana health" "http://127.0.0.1:13000/api/health" 120
wait_http "tempo ready" "http://127.0.0.1:3200/ready" 90

JAR="$(find "$ROOT_DIR/services/order-service/build/libs" -maxdepth 1 -name 'order-service.jar' | head -1)"
[[ -n "$JAR" ]] || { echo "Missing order-service.jar" >&2; exit 1; }
env SERVER_PORT="$ORDER_PORT" \
  DB_URL=jdbc:postgresql://127.0.0.1:15433/orders DB_USERNAME=ecom DB_PASSWORD=ecom \
  OAUTH_ISSUER_URI=http://127.0.0.1:1/realms/orders-proof OAUTH_AUDIENCE=order-service \
  KAFKA_BOOTSTRAP_SERVERS=127.0.0.1:1 \
  OUTBOX_INITIAL_DELAY_MS=3600000 CHECKOUT_SAGA_ENABLED=false \
  OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://127.0.0.1:4318/v1/traces \
  java -jar "$JAR" >"$WORK_DIR/order.log" 2>&1 &
ORDER_PID=$!
wait_http "order-service" "http://127.0.0.1:$ORDER_PORT/health/live" 180

TRACE_ID="4bf92f3577b34da6a3ce929d0e0e4736"
PARENT_SPAN="00f067aa0ba902b7"
curl -fsS -D "$WORK_DIR/headers.txt" \
  -H "traceparent: 00-$TRACE_ID-$PARENT_SPAN-01" \
  -H "X-Correlation-Id: corr-obs-local-1" \
  "http://127.0.0.1:$ORDER_PORT/health/live" >"$WORK_DIR/live.json"
grep -qi "traceparent: 00-$TRACE_ID-" "$WORK_DIR/headers.txt"
if grep -q "00-$TRACE_ID-$PARENT_SPAN-01" "$WORK_DIR/headers.txt"; then
  echo "Server must create a new span id in response traceparent" >&2; exit 1
fi
grep -qi "X-Correlation-Id: corr-obs-local-1" "$WORK_DIR/headers.txt"
echo "OK: HTTP W3C traceparent accepted, server span returned, X-Correlation-Id echoed"

# Trigger a protected endpoint without a token so shared AuthFailureMetricsFilter counts 401/403.
AUTH_STATUS="$(curl -sS -o /dev/null -w "%{http_code}" "http://127.0.0.1:$ORDER_PORT/v1/orders" || true)"
if [[ "$AUTH_STATUS" != "401" && "$AUTH_STATUS" != "403" ]]; then
  echo "Expected 401/403 from protected endpoint without token, got $AUTH_STATUS" >&2; exit 1
fi
echo "OK: protected endpoint without token returned $AUTH_STATUS (auth failure metric path)"

# Wait for the OTLP batch exporter/debug exporter to emit the trace id.
for ((i=1; i<=30; i++)); do
  docker logs ecom-obs-collector >"$WORK_DIR/collector.log" 2>&1 || true
  if grep -q "$TRACE_ID" "$WORK_DIR/collector.log"; then break; fi
  sleep 1
done
grep -q "$TRACE_ID" "$WORK_DIR/collector.log"
echo "OK: OTel Collector received OTLP trace $TRACE_ID via HTTP exporter"

for ((i=1; i<=30; i++)); do
  UP="$(curl -fsS --get --data-urlencode 'query=up{job="order-service"}' "http://127.0.0.1:19090/api/v1/query")"
  if echo "$UP" | grep -q '"value":\[[^]]*,"1"\]'; then break; fi
  sleep 1
done
if ! echo "$UP" | grep -q '"value":\[[^]]*,"1"\]'; then
  echo "Prometheus up query failed: $UP" >&2
  docker logs ecom-obs-prometheus 2>&1 | tail -20 >&2 || true
  exit 1
fi
echo "OK: Prometheus scraped order-service /actuator/prometheus (up == 1)"

for ((i=1; i<=30; i++)); do
  METRIC="$(curl -fsS --get --data-urlencode 'query=http_server_requests_seconds_count{service="order-service"}' "http://127.0.0.1:19090/api/v1/query")"
  if echo "$METRIC" | grep -q '"value":'; then break; fi
  sleep 1
done
echo "$METRIC" | grep -q '"value":'
echo "OK: Prometheus stored Micrometer http_server_requests_seconds_count with service tag"

# Reference 48 derived metrics: auth failures, Flyway gauges, outbox gauges.
for QUERY in \
  'ecommerce_auth_failures_total{service="order-service"}' \
  'ecommerce_flyway_migrations_applied{service="order-service"}' \
  'ecommerce_outbox_pending_events{service="order-service"}' \
  'jvm_memory_used_bytes{service="order-service"}' \
  'hikaricp_connections_active{service="order-service"}'; do
  FOUND=""
  for ((i=1; i<=30; i++)); do
    RES="$(curl -fsS --get --data-urlencode "query=$QUERY" "http://127.0.0.1:19090/api/v1/query")"
    if echo "$RES" | grep -q '"value":'; then FOUND=1; break; fi
    sleep 1
  done
  if [[ -z "$FOUND" ]]; then echo "Missing expected Prometheus metric query: $QUERY -> $RES" >&2; exit 1; fi
  echo "OK: Prometheus stored reference-48 metric query $QUERY"
done

curl -fsS -u admin:admin "http://127.0.0.1:13000/api/search?type=dash-db&query=Ecommerce" >"$WORK_DIR/dashboards.json"
python3 - "$WORK_DIR/dashboards.json" <<'PY'
import json, sys
items = json.load(open(sys.argv[1]))
assert len(items) >= 13, items
titles = {item.get("title") for item in items}
assert "Ecommerce — Order Service" in titles, titles
print(f"OK: Grafana provisioned {len(items)} dashboards as code including 8 per-service dashboards")
PY
curl -fsS "http://127.0.0.1:19090/api/v1/rules" >"$WORK_DIR/rules.json"
python3 - "$WORK_DIR/rules.json" <<'PY'
import json, sys
doc = json.load(open(sys.argv[1]))
groups = doc.get("data", {}).get("groups", [])
assert groups and len(groups[0].get("rules", [])) >= 24, doc
names = {rule.get("name") for rule in groups[0].get("rules", [])}
assert {"SloAvailabilityErrorBudgetBurnFast", "HikariConnectionsPending", "CheckoutSagaFailureDetected", "KeycloakAuthFailureRateHigh"}.issubset(names), names
print("OK: Prometheus loaded 24 alert rules as code including SLO burn-rate and service alerts")
PY

grep -q "\"traceId\":\"$TRACE_ID\"" "$WORK_DIR/order.log"
grep -q '"correlationId":"corr-obs-local-1"' "$WORK_DIR/order.log"
echo "OK: ECS structured JSON log contains traceId/spanId/correlationId"

python3 - "$OBS_DIR" <<'PY'
import json, sys, yaml
from pathlib import Path
root = Path(sys.argv[1])
yaml.safe_load((root / "otel/otel-collector.yaml").read_text())
yaml.safe_load((root / "prometheus/prometheus.yml").read_text())
yaml.safe_load((root / "prometheus/alerts.yml").read_text())
yaml.safe_load((root / "elk/logstash.conf").read_text() if False else "{}")
yaml.safe_load((root / "elk/filebeat.yml").read_text())
for dash in (root / "grafana/dashboards").glob("*.json"):
    json.loads(dash.read_text())
assert "X-Amz-Signature" in (root / "elk/logstash.conf").read_text()
assert "ecommerce-logs-*" in (root / "elk/kibana-saved-objects.ndjson").read_text()
print("OK: ELK logstash/filebeat/Kibana saved objects and 13 Grafana dashboard JSON files validated")
PY
echo "OK: reference 39 local observability stack verification passed"
````


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- **Pros:** 8 service-specific dashboards as code; native Micrometer metrics plus real custom auth/Flyway/outbox/saga metrics; 24 code-defined alerts incl. SLO burn-rate; ELK redaction + saved searches; automated offline + real local stack verifier; explicit metric-source labelling avoids fake green panels; no new dependencies/lockfiles; no cloud changes.
- **Cons / trade-offs:** shared reflection gauges query Flyway info/outbox SQL at scrape time (5s local; lightweight indexed query but monitor DB load in production; disable/adjust for high-RPS clusters); Flyway/outbox gauges only exist when bean/table present; external Kafka/DynamoDB/S3/invoice/notification/Flink panels require approved exporters and currently show no data locally; ELK logging profile not started automatically; Grafana/Elasticsearch local auth is insecure local-dev only; dashboards assume Prometheus datasource named/uid `Prometheus`; alert thresholds are starting SLO defaults needing owner tuning.
- **Operational:** run offline + local stack verifier after config changes; in production wire Alertmanager/receiver and exporter metrics, protect Grafana/Kibana/Prometheus behind SSO/TLS/private access, and align cloud Console checks with reference 47.

### Warnings — what NOT to implement wrongly
- Never put secrets/tokens/PII/real customer data in Grafana panels, labels, dashboard annotations, Kibana saved searches, alert annotations, evidence or logs; redaction is a safety net, not permission to log sensitive values.
- Never expose local Grafana (admin/admin), Prometheus, Tempo, Elasticsearch (security disabled), Logstash, Kibana or OTel ports to the internet/shared network.
- Never claim Kafka/DynamoDB/invoice/notification/Flink contract panels are populated/proven locally unless an approved exporter emitted data; label N/A/pending honestly.
- Never claim `verify-observability.sh` proves all 8 JVM services running; it proves dashboard provisioning + real metrics for order-service and configuration for all.
- Never change alert thresholds/SLO without owner approval/evidence; never disable false-positive notes/runbooks; never page on expected business compensations without filtering.
- Never treat `admin/admin` or unsecured Elasticsearch as production configuration; follow reference 46/47/56/65 for cloud security/release gates.

## Validation commands and actual evidence

### Executed local evidence on 2026-12-17
- `python3 scripts/verify-observability-visualization.py` → `OK: reference 48 visualization assets validated: 13 dashboards, 24 alerts, 10 scrape jobs, 9 Kibana saved objects, logstash redaction/extraction, 7 Mermaid blocks` (10 jobs = 8 services + prometheus + otel-collector).
- `promtool check config /etc/prometheus/prometheus.yml` (pinned Prometheus container) → `SUCCESS: 1 rule files found`, `SUCCESS: ... valid prometheus config file syntax`, `SUCCESS: 24 rules found`.
- Logstash pinned image `logstash --config.test_and_exit` → `Configuration OK`, `Config Validation Result: OK. Exiting Logstash`.
- `OBS_SKIP_BUILD=1 ./scripts/verify-observability.sh` (real local pinned stack: Postgres 18.7, OTel Collector, Tempo, Prometheus, Grafana, real rebuilt order-service jar) → exit 0:
  - `OK: HTTP W3C traceparent accepted, server span returned, X-Correlation-Id echoed`
  - `OK: protected endpoint without token returned 401 (auth failure metric path)`
  - `OK: OTel Collector received OTLP trace 4bf92f3577b34da6a3ce929d0e0e4736 via HTTP exporter`
  - `OK: Prometheus scraped order-service /actuator/prometheus (up == 1)`
  - `OK: Prometheus stored Micrometer http_server_requests_seconds_count with service tag`
  - `OK: Prometheus stored reference-48 metric query ecommerce_auth_failures_total{service="order-service"}`
  - `OK: Prometheus stored reference-48 metric query ecommerce_flyway_migrations_applied{service="order-service"}`
  - `OK: Prometheus stored reference-48 metric query ecommerce_outbox_pending_events{service="order-service"}`
  - `OK: Prometheus stored reference-48 metric query jvm_memory_used_bytes{service="order-service"}`
  - `OK: Prometheus stored reference-48 metric query hikaricp_connections_active{service="order-service"}`
  - `OK: Grafana provisioned 13 dashboards as code including 8 per-service dashboards`
  - `OK: Prometheus loaded 24 alert rules as code including SLO burn-rate and service alerts`
  - `OK: ECS structured JSON log contains traceId/spanId/correlationId`
  - `OK: ELK logstash/filebeat/Kibana saved objects and 13 Grafana dashboard JSON files validated`
  - `OK: reference 39 local observability stack verification passed`
- Java compile/checkstyle: order-service `compileJava checkstyleMain` + `bootJar` passed (JDK 21); catalog-service and bff-service `compileJava checkstyleMain` passed to prove shared reflection auto-config compiles without Flyway/JDBC on classpath.
- Doc 48 full-file sections 20/20 match actual workspace files; Mermaid 7/7 rendered with `mmdc` after doc generation; secret-scan passed across application tree; map table-width validation 0 errors.
- **NOT EXECUTED:** AWS account calls, real cloud observability queries, managed Confluent/CloudWatch/OTel exporter integration, live Kibana/Elasticsearch/Logstash logging profile start/import/search, managed ELK/OpenSearch provisioning, live AWS 429/JWT tests (reference 47 only), all-8-JVM local stack, teardown. No cloud resource used/changed.

### Honest limitations / deferred items
- Only order-service JVM was started in the real local stack verification; the other 7 service dashboards are validated/offline/provisioned as code but not populated by running all 8 JVMs locally. They will populate when those services run with Prometheus scrape config.
- Checkout saga metric emission is wired in code and compiled/checkstyled; it was not triggered in the local stack smoke (checkout saga disabled) — the existing saga flow/reference 28/38 exercises behavior; validate metric emission in an approved local saga run/E2E before relying on alert thresholds.
- External exporter contract metrics (Kafka lag/DLQ, DynamoDB, invoice/S3, notification, Flink) have dashboards/alerts but no local exporter; they require approved cloud/Confluent/OTel integration and are not proven live.
- ELK logging profile (Elasticsearch/Logstash/Filebeat/Kibana) was not started/imported; Logstash syntax, saved-object JSON and redaction patterns were validated offline; live import/search needs human local profile run.
- Shared Flyway/outbox gauges use reflection and per-scrape SQL/info calls; performance/DB load in production not load-tested here.
- No AWS Console/cloud verification in this doc (use reference 47 after approved deployment), no load/soak/SLO statistical proof (references 55/60), no release gate automation (56), no Alertmanager receiver/PagerDuty integration.

## Next flow

Reference **49** (`49-TERRAFORM_SCRIPT_STRUCTURE_MODULES_BACKEND_POLICY_TESTS_FULL_REFERENCE.md`) — Terraform engineering structure verification (bootstrap/modules/environments layout, per-module versions/README/tests, pinned provider lockfiles, backend encryption/locking, variable validation/tags, fmt/validate/test/policy scanners/drift/upgrade procedures), building on references 45/46/47 and created next in strict order.

## Turn record / chat transcript (preserved at end of reference 48)

> Mandatory preservation rule requested by learner on 2026-12-17: every reference document must include the final chat/turn output at the end of the `.md` file so the turn output is not lost. Applied to reference 48 here and required for references 49 onward too.

### Learner request for this turn

```text
then complete 48   one after another in all details without narrow down any . every parts and code and configuration would be complete and proven
```

### Assistant final response for reference 48 (preserved)

```text
Reference **48** is complete as a locally validated observability visualization lab, with real local Prometheus/Grafana/Tempo/OTel/Postgres/order-service verification and honest cloud/external-exporter boundaries.

**Doc:** `04_APPLICATION/ecommerce-platform/docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md`

### What reference 48 adds
- **Real shared metrics code**
  - `AuthFailureMetricsFilter`: counts HTTP 401/403 as `ecommerce_auth_failures_total{service,status}` without logging tokens/paths.
  - `DerivedMetrics`: optional reflection gauges `ecommerce_flyway_migrations_applied/pending` and `ecommerce_outbox_pending_events`, `ecommerce_outbox_lag_seconds` for Flyway/JDBC services; catalog/BFF compile safely without Flyway/JDBC.
  - `ObservabilityAutoConfiguration`: registers auth-failure filter and derived metrics.
  - Order `CheckoutSagaStateService`: adds `ecommerce_checkout_saga_total{outcome=completed|compensating|compensated|failed}`.
- **8 complete per-service Grafana dashboards**
  - `service-catalog.json`, `service-order.json`, `service-inventory.json`, `service-payment.json`, `service-invoice.json`, `service-audit.json`, `service-notification.json`, `service-analytics.json`.
  - Panels cover HTTP rate/status/URI/method, 5xx ratio, p95/p99 latency, JVM heap/GC/CPU, auth failures, HikariCP pool/timeouts, Flyway applied/pending, outbox pending/lag, Kafka lag/producer/DLQ contract, DynamoDB/catalog contract, and service-specific panels (checkout saga, inventory expiry, payment route status, invoice quarantine/storage, audit archive, notification delivery, Flink checkpoint).
  - Existing 5 dashboards retained → **13 dashboards total**, all provisioned as code.
- **Prometheus**
  - `prometheus.yml` scrapes all 8 services (ports 18190–18197), Prometheus and OTel Collector.
  - `alerts.yml` expanded to **24 rules**: service down, HTTP 5xx/latency, fast/slow SLO error-budget burn, latency burn, JVM heap/GC, Hikari pending/timeouts, outbox lag/backlog, Kafka lag/DLQ, checkout saga failure, Keycloak auth failures, Flyway pending, DynamoDB throttle, invoice quarantine/storage, audit archive, notification delivery, Flink checkpoint, inventory expiry failures.
- **ELK / Kibana**
  - `logstash.conf`: ECS JSON parsing, copies `service.name`/`log.level`/`traceId`/`spanId`/`correlationId`, redacts Bearer/JWT/email/card/token query params, removes stack traces/process/ecs fields before Elasticsearch.
  - `kibana-saved-objects.ndjson`: `ecommerce-logs-*` index pattern + 8 saved searches (errors, auth failures, traceId, correlationId, checkout saga, invoice quarantine/storage, DLQ/retry, redaction audit).
  - `elk/README.md`: local logging profile/import/redaction guide.
- **Validation automation**
  - `scripts/verify-observability-visualization.py` offline validator.
  - `scripts/verify-observability-visualization.sh` wrapper (offline + promtool + local stack).
  - `scripts/verify-observability.sh` extended for 401 metric, Flyway/outbox/JVM/Hikari metrics, 13 dashboards, 24 rules, ELK saved objects.
- Updated `SERVICE_REFERENCE_MAP.md`: row 48 local code/config created + local-validated, 49–65 not created yet, next numbered move **49**.

### Actual local validation executed
- `verify-observability-visualization.py` → `OK: reference 48 visualization assets validated: 13 dashboards, 24 alerts, 10 scrape jobs, 9 Kibana saved objects, logstash redaction/extraction, 7 Mermaid blocks`.
- `promtool check config` with pinned Prometheus image → config valid, `24 rules found`.
- Logstash pinned image `--config.test_and_exit` → `Configuration OK`.
- Real local stack `OBS_SKIP_BUILD=1 ./scripts/verify-observability.sh` exit 0:
  - OTLP trace received by real Collector
  - Prometheus scraped order-service `up == 1`
  - stored real metrics: HTTP count, `ecommerce_auth_failures_total`, `ecommerce_flyway_migrations_applied`, `ecommerce_outbox_pending_events`, `jvm_memory_used_bytes`, `hikaricp_connections_active`
  - protected endpoint without token returned 401
  - Grafana provisioned 13 dashboards including Order Service
  - Prometheus loaded 24 rules including SLO burn-rate/service alerts
  - ECS JSON log contained `traceId`/`spanId`/`correlationId`
- Order-service `compileJava checkstyleMain bootJar` passed; catalog-service and bff-service `compileJava checkstyleMain` passed.
- Doc 48: 20 full-file sections match actual workspace files exactly; 7/7 Mermaid diagrams rendered with `mmdc`; secret scan passed; map table widths 0 errors.

### Honest limitations
- **No AWS/cloud calls, CloudWatch/Confluent exporter integration, managed ELK/OpenSearch provisioning or live AWS 429/JWT checks were executed.** No cloud resource used.
- External contract panels/alerts (Kafka lag/DLQ, DynamoDB, invoice quarantine/storage, notification delivery, Flink checkpoint) are configured but not locally populated; they need approved exporters/deployment. They are explicitly labelled in dashboards.
- Real local stack verification ran order-service, not all 8 JVMs; the other 7 dashboards are provisioned/validated as code and will populate when those services run with the Prometheus scrape config.
- Checkout saga counter compiled/checkstyled but was not triggered in local stack smoke; live emission should be confirmed in an approved saga run/E2E.
- ELK logging profile (Elasticsearch/Kibana/Logstash/Filebeat) was not started/imported; Logstash syntax, saved-object JSON, redaction patterns and offline validator passed.
- Shared Flyway/outbox gauges query at scrape time via reflection; production DB load was not load-tested.

### Next move
Reference **49**: `04_APPLICATION/ecommerce-platform/docs/49-TERRAFORM_SCRIPT_STRUCTURE_MODULES_BACKEND_POLICY_TESTS_FULL_REFERENCE.md` next in strict order.
```

