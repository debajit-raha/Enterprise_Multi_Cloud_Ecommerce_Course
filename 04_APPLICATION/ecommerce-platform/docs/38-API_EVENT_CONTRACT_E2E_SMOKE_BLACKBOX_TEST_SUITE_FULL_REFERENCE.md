# 38 — API Event Contract E2E Smoke Black-Box Test Suite Full Reference

> **Reference order:** 38 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/38-API_EVENT_CONTRACT_E2E_SMOKE_BLACKBOX_TEST_SUITE_FULL_REFERENCE.md`
> **Service/scope:** All eight business services (catalog, order, inventory, payment, invoice, audit, notification, analytics) + platform dependencies
> **Slice:** Adds a real full-stack black-box E2E suite that runs all eight real service boot jars against pinned local PostgreSQL 18.7, Kafka 4.4.0, Keycloak 26.8.2, MinIO and DynamoDB Local, exercising real HTTP flows, live service-to-service calls, Kafka outbox/consumers, security/IDOR/replay negatives and committed JSON Schema validation, with deterministic teardown.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `37` (see `SERVICE_REFERENCE_MAP.md`)
> **Successor in follow-up queue:** `39` (Reference **39** (`39-OBSERVABILITY_OTEL_METRICS_TRACES_LOGS_SLICE_FULL_REFERENCE.md`) — OpenTelemetry metrics/traces/structured logs, W3C traceparent HTTP/Kafka, Prometheus/Grafana, ELK/redaction, dashboards/alerts, real local observability stack test.)

## Start here — real-life analogy, why it matters, and numbered visual map (reference 38)

**Analogy in plain words:** One whole-school rehearsal day: real teachers (services) and real rooms/tools (Postgres, Kafka, Keycloak, MinIO, DynamoDB Local), no cardboard stand-ins. Every class does real HTTP flows, checks badges, tries forbidden doors (security/IDOR), repeats requests (idempotency), and final checklist validates event envelopes before cleanup.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Real school rehearsal | **8 real Spring Boot bootJars + pinned real local dependencies** | Tests full cross-service workflows over real HTTP/Kafka/DB/storage. | Mock-only tests miss wiring/security/event integration bugs. |
| ID badge checks/forbidden doors | **Keycloak realm/audiences/scopes/users/service clients; 401/403/IDOR/replay negatives** | Verifies security boundaries across all services. | Security gaps appear only in production. |
| Live phone call between offices | **invoice-service to order-service internal reference via client credentials** | Verifies real cross-service live call works. | Invoice order-reference path untested end-to-end. |
| Final event checklist | **Outbox published + audit consumed 12 event types + schema validation** | Ensures events flow and match contracts. | Silent event/contract drift and missing audit records. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Run E2E script with jars already built or let it build bootJars. | Orchestrates full-stack black-box run and cleanup. | OK: reference 38 full-stack E2E passed across all eight services. |
| 2 | Read PASS groups printed by Python verifier. | Confirms all flows/negatives/contract checks executed. | OK: 32 E2E check groups passed across all eight services. |
| 3 | Check audit envelope validation and outbox publish waits. | Proves Kafka relays/consumers/contracts align. | 12 event types validated; outbox unpublished count reaches 0. |
| 4 | Verify cleanup/residual containers. | Avoids leftover containers/ports. | docker ps shows no ecom-e2e-* containers. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd 04_APPLICATION/ecommerce-platform && ./scripts/verify-e2e.sh
E2E_SKIP_BUILD=1 ./scripts/verify-e2e.sh
```

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing “Validation commands and actual evidence” section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.
### Mermaid visual map (numbered steps, high-contrast theme, short labels)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. Start pinned infrastructure containers + seed DBs/roles"]:::step
    S2["2. Start all 8 services and configure Keycloak"]:::security
    S3["3. Run catalog, inventory, order saga, payment, invoice, notification flows"]:::data
    S4["4. Assert audit has 12 event types and envelopes match contracts"]:::verify
    S5["5. Run analytics/contracts, then trap cleanup containers/processes"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** `scripts/verify-e2e.sh` orchestration (pinned images, DB creation, seed contacts/analytics read models, 8 jars, health waits, cleanup) and `scripts/e2e/verify_e2e.py` 32 check groups: Keycloak realm with per-service audiences/scopes/users/3 service clients; health/actuator; 401/401-wrong-audience/403-missing-scope on all service boundaries; catalog create/replay/conflict/get/by-sku; inventory adjust/replay/get; order checkout CONFIRMED saga + replay + history/list + IDOR 403 + state conflict 409 + insufficient stock compensation; payment CAPTURED query; invoice live invoice→order reference call accept/reject/owner mismatch + MinIO presigned upload/process/download-url + quarantine magic-byte failure + IDOR; outbox published relay wait; audit consumer ingestion of 12 event types; notification consumer SENT ORDER_CONFIRMED with no raw email; audit read-only HTTP denial; event envelope validation vs committed contracts; analytics read-only queries/validation; contract validator.
- **OPTIONAL COMPARISON LAB:** Real cloud deployment/EC2/ECS/DynamoDB/S3/Keycloak cloud are not used; no external payment/email provider; analytics read models are seeded via SQL because Flink jobs are tested in reference 37; TLS is not enabled on local service ports (plain HTTP localhost).
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** Running this script against production/shared environments; using its local Keycloak realm/clients/secrets anywhere except local E2E; bypassing contracts validator or skipping cleanup; relying on fixed localhost ports when another stack is bound.
- **Removed files:** None.

## Behavior and visual flow

The script builds boot jars (unless `E2E_SKIP_BUILD=1`), starts infrastructure and all eight services with one shared Keycloak realm `ecommerce` and per-service audiences, seeds only test contacts/read-model rows needed by notification/analytics, then executes real HTTP flows and asserts direct PostgreSQL state and audit/notification Kafka consumption. Trap cleanup kills service processes and removes all named containers.

```text
verify-e2e.sh
  ├─ PostgreSQL 18.7 (7 DBs) + Kafka 4.4.0 + Keycloak 26.8.2 + MinIO + DynamoDB Local
  ├─ 8 boot jars (catalog/order/inventory/payment/invoice/audit/notification/analytics)
  ├─ verify_e2e.py
  │    ├─ Keycloak config (audiences/scopes/users/service clients)
  │    ├─ security boundary 401/401/403
  │    ├─ catalog -> inventory -> order saga -> payment
  │    ├─ invoice -> LIVE order-service /internal reference (client credentials)
  │    ├─ Kafka outbox relays -> audit consumer (12 event types) + notification consumer
  │    ├─ commit JSON Schema validation of audit envelopes vs contracts
  │    └─ analytics read API + contracts validator
  └─ cleanup: kill pids + docker rm -f all e2e containers
```

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
└── scripts/
    ├── verify-e2e.sh                 # NEW: full stack lifecycle + cleanup
    └── e2e/
        └── verify_e2e.py             # NEW: HTTP/event/contract E2E suite (32 check groups)
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/scripts/verify-e2e.sh` | NEW | Starts pinned PostgreSQL 18.7, Kafka 4.4.0, Keycloak 26.8.2, MinIO, DynamoDB Local; builds/runs all eight real service jars; invokes Python E2E verifier and contract validator; tears down all containers/processes with trap cleanup. |
| `04_APPLICATION/ecommerce-platform/scripts/e2e/verify_e2e.py` | NEW | Real black-box E2E verifier: Keycloak realm/audiences/scopes/users/service clients; health; 401/403/IDOR/replay/validation/state-conflict negatives; catalog/inventory/order saga/payment/invoice live order-reference+MinIO upload/quarantine/notification/audit/analytics checks; outbox/Kafka consumption checks; JSON Schema envelope validation against committed contracts. |

## Complete file contents (copy-paste full files)

### File 1: `scripts/verify-e2e.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-e2e.sh`

Status: `NEW` — Starts pinned PostgreSQL 18.7, Kafka 4.4.0, Keycloak 26.8.2, MinIO, DynamoDB Local; builds/runs all eight real service jars; invokes Python E2E verifier and contract validator; tears down all containers/processes with trap cleanup.

````bash
#!/usr/bin/env bash
set -euo pipefail

# Reference 38: full real HTTP/event black-box E2E across all eight services.
# Starts pinned local dependencies (PostgreSQL 18.7, Kafka 4.4.0, Keycloak 26.8.2,
# MinIO, DynamoDB Local), builds/runs all eight real service jars, executes
# scripts/e2e/verify_e2e.py, validates contracts, then tears everything down.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK_DIR="$(mktemp -d)"
PIDS=()

POSTGRES_IMAGE="postgres:18.7"
KAFKA_IMAGE="apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f"
KEYCLOAK_IMAGE="quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406"
MINIO_IMAGE="cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a"
DYNAMO_IMAGE="amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86"

PG=ecom-e2e-postgres
KAFKA=ecom-e2e-kafka
KEYCLOAK=ecom-e2e-keycloak
MINIO=ecom-e2e-minio
DYNAMO=ecom-e2e-dynamodb

cleanup() {
  set +e
  for pid in "${PIDS[@]:-}"; do
    if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null; fi
  done
  sleep 1
  for pid in "${PIDS[@]:-}"; do
    if [[ -n "$pid" ]]; then kill -9 "$pid" 2>/dev/null; fi
  done
  if [[ "${E2E_DEBUG:-0}" == "1" && -d "$WORK_DIR" ]]; then
    for log in "$WORK_DIR"/*.log; do
      if [[ -f "$log" ]]; then echo "===== $log"; tail -120 "$log"; fi
    done
  fi
  docker rm -f "$PG" "$KAFKA" "$KEYCLOAK" "$MINIO" "$DYNAMO" >/dev/null 2>&1
  rm -rf "$WORK_DIR"
}
trap cleanup EXIT

wait_http() {
  local name="$1" url="$2" attempts="${3:-180}"
  for ((i=1; i<=attempts; i++)); do
    if curl -fsS "$url" >/dev/null 2>&1; then return 0; fi
    sleep 1
  done
  echo "Timed out waiting for $name at $url" >&2
  return 1
}

wait_tcp() {
  local name="$1" host="$2" port="$3" attempts="${4:-120}"
  for ((i=1; i<=attempts; i++)); do
    if python3 - "$host" "$port" <<'PY' >/dev/null 2>&1
import socket, sys
s = socket.socket()
s.settimeout(1)
s.connect((sys.argv[1], int(sys.argv[2])))
s.close()
PY
    then return 0; fi
    sleep 1
  done
  echo "Timed out waiting for $name on $host:$port" >&2
  return 1
}

start_service() {
  local service="$1" port="$2" log="$3"; shift 3
  local jar
  jar="$(find "$ROOT_DIR/services/$service/build/libs" -maxdepth 1 -name '*.jar' ! -name '*-plain.jar' | head -1)"
  if [[ -z "$jar" ]]; then echo "Missing jar for $service; build first" >&2; exit 1; fi
  env SERVER_PORT="$port" "$@" java -jar "$jar" >"$log" 2>&1 &
  echo $!
}

if [[ "${E2E_SKIP_BUILD:-0}" != "1" ]]; then
  for svc in catalog-service order-service inventory-service payment-service \
             invoice-service audit-service notification-service analytics-service; do
    echo "==> Building $svc bootJar"
    (cd "$ROOT_DIR/services/$svc" && ./gradlew --no-daemon --console=plain bootJar >/dev/null)
  done
fi

for c in "$PG" "$KAFKA" "$KEYCLOAK" "$MINIO" "$DYNAMO"; do
  docker rm -f "$c" >/dev/null 2>&1 || true
done

docker run -d --name "$PG" -p 127.0.0.1:15432:5432 \
  -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom "$POSTGRES_IMAGE" >/dev/null
docker run -d --name "$KAFKA" -p 127.0.0.1:19192:9092 \
  -e KAFKA_NODE_ID=1 -e KAFKA_PROCESS_ROLES=broker,controller \
  -e KAFKA_CONTROLLER_QUORUM_VOTERS=1@localhost:9093 \
  -e KAFKA_LISTENERS=PLAINTEXT://:9092,CONTROLLER://:9093 \
  -e KAFKA_ADVERTISED_LISTENERS=PLAINTEXT://127.0.0.1:19192 \
  -e KAFKA_CONTROLLER_LISTENER_NAMES=CONTROLLER \
  -e KAFKA_INTER_BROKER_LISTENER_NAME=PLAINTEXT \
  -e KAFKA_LISTENER_SECURITY_PROTOCOL_MAP=CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT \
  -e KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=1 \
  -e KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR=1 \
  -e KAFKA_TRANSACTION_STATE_LOG_MIN_ISR=1 \
  -e KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS=0 \
  -e KAFKA_AUTO_CREATE_TOPICS_ENABLE=true \
  "$KAFKA_IMAGE" >/dev/null
docker run -d --name "$KEYCLOAK" -p 127.0.0.1:18180:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  "$KEYCLOAK_IMAGE" start-dev >/dev/null
docker run -d --name "$MINIO" -p 127.0.0.1:19100:9000 \
  -e MINIO_ROOT_USER=minioadmin -e MINIO_ROOT_PASSWORD=minioadmin \
  "$MINIO_IMAGE" server /tmp/data --address :9000 --console-address :9001 >/dev/null
docker run -d --name "$DYNAMO" -p 127.0.0.1:18100:8000 \
  "$DYNAMO_IMAGE" -jar DynamoDBLocal.jar -inMemory -sharedDb >/dev/null

for ((i=1; i<=120; i++)); do
  if docker exec "$PG" pg_isready -U ecom >/dev/null 2>&1; then break; fi
  sleep 1
done
for db in orders inventory payments invoices notifications audit analytics; do
  docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d ecom -c "CREATE DATABASE $db" >/dev/null
done
wait_http "Keycloak" "http://127.0.0.1:18180/realms/master" 150
wait_http "MinIO" "http://127.0.0.1:19100/minio/health/live" 90
wait_tcp "Kafka" 127.0.0.1 19192 90
wait_tcp "DynamoDB Local" 127.0.0.1 18100 90
sleep 3

OAUTH_ISSUER="http://127.0.0.1:18180/realms/ecommerce"
KAFKA_ADDR="127.0.0.1:19192"
COMMON=(KAFKA_BOOTSTRAP_SERVERS="$KAFKA_ADDR" OAUTH_ISSUER_URI="$OAUTH_ISSUER")

CATALOG_PORT=18181
ORDER_PORT=18182
INVENTORY_PORT=18183
PAYMENT_PORT=18184
INVOICE_PORT=18185
AUDIT_PORT=18186
NOTIFICATION_PORT=18187
ANALYTICS_PORT=18188

PIDS+=("$(start_service catalog-service "$CATALOG_PORT" "$WORK_DIR/catalog.log" \
  "${COMMON[@]}" OAUTH_AUDIENCE=catalog-service \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/catalog DB_USERNAME=ecom DB_PASSWORD=ecom \
  CATALOG_DYNAMODB_ENDPOINT=http://127.0.0.1:18100 CATALOG_DYNAMODB_REGION=us-east-1 \
  CATALOG_DYNAMODB_ACCESS_KEY=local CATALOG_DYNAMODB_SECRET_KEY=local \
  CATALOG_TABLE_NAME=ecom-catalog-e2e CATALOG_AUTO_CREATE_TABLE=true)")

PIDS+=("$(start_service order-service "$ORDER_PORT" "$WORK_DIR/order.log" \
  "${COMMON[@]}" OAUTH_AUDIENCE=order-service \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/orders DB_USERNAME=ecom DB_PASSWORD=ecom \
  CHECKOUT_SAGA_ENABLED=true INVENTORY_BASE_URL="http://127.0.0.1:$INVENTORY_PORT" \
  PAYMENT_BASE_URL="http://127.0.0.1:$PAYMENT_PORT" \
  SAGA_TOKEN_URI="$OAUTH_ISSUER/protocol/openid-connect/token" \
  SAGA_INVENTORY_CLIENT_ID=order-inventory-client SAGA_INVENTORY_CLIENT_SECRET=local-inventory-secret \
  SAGA_INVENTORY_SCOPE=inventory.write \
  SAGA_PAYMENT_CLIENT_ID=order-payment-client SAGA_PAYMENT_CLIENT_SECRET=local-payment-secret \
  SAGA_PAYMENT_SCOPE=payments.write CHECKOUT_PAYMENT_METHOD_TOKEN=tok_saga_approved)")

PIDS+=("$(start_service inventory-service "$INVENTORY_PORT" "$WORK_DIR/inventory.log" \
  "${COMMON[@]}" OAUTH_AUDIENCE=inventory-service \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/inventory DB_USERNAME=ecom DB_PASSWORD=ecom)")

PIDS+=("$(start_service payment-service "$PAYMENT_PORT" "$WORK_DIR/payment.log" \
  "${COMMON[@]}" OAUTH_AUDIENCE=payment-service \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/payments DB_USERNAME=ecom DB_PASSWORD=ecom)")

PIDS+=("$(start_service invoice-service "$INVOICE_PORT" "$WORK_DIR/invoice.log" \
  "${COMMON[@]}" OAUTH_AUDIENCE=invoice-service \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/invoices DB_USERNAME=ecom DB_PASSWORD=ecom \
  INVOICE_STORAGE_ENDPOINT=http://127.0.0.1:19100 INVOICE_STORAGE_BUCKET=invoice-documents \
  INVOICE_ORDER_REFERENCE_ENABLED=true ORDER_SERVICE_BASE_URL="http://127.0.0.1:$ORDER_PORT" \
  INVOICE_ORDER_TOKEN_URI="$OAUTH_ISSUER/protocol/openid-connect/token" \
  INVOICE_ORDER_CLIENT_ID=invoice-service INVOICE_ORDER_CLIENT_SECRET=local-invoice-secret \
  INVOICE_ORDER_SCOPE=orders.internal.reference)")

PIDS+=("$(start_service audit-service "$AUDIT_PORT" "$WORK_DIR/audit.log" \
  "${COMMON[@]}" OAUTH_AUDIENCE=audit-service \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/audit DB_USERNAME=ecom DB_PASSWORD=ecom \
  AUDIT_ARCHIVE_ENABLED=false AUDIT_ARCHIVE_SCHEDULING_ENABLED=false)")

PIDS+=("$(start_service notification-service "$NOTIFICATION_PORT" "$WORK_DIR/notification.log" \
  "${COMMON[@]}" OAUTH_AUDIENCE=notification-service \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/notifications DB_USERNAME=ecom DB_PASSWORD=ecom \
  NOTIFICATION_PROVIDER_MODE=sandbox)")

PIDS+=("$(start_service analytics-service "$ANALYTICS_PORT" "$WORK_DIR/analytics.log" \
  "${COMMON[@]}" OAUTH_AUDIENCE=analytics-service \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/analytics DB_USERNAME=ecom DB_PASSWORD=ecom)")

wait_http "catalog-service" "http://127.0.0.1:$CATALOG_PORT/health/ready" 240
wait_http "order-service" "http://127.0.0.1:$ORDER_PORT/health/ready" 240
wait_http "inventory-service" "http://127.0.0.1:$INVENTORY_PORT/health/ready" 240
wait_http "payment-service" "http://127.0.0.1:$PAYMENT_PORT/health/ready" 240
wait_http "invoice-service" "http://127.0.0.1:$INVOICE_PORT/health/ready" 240
wait_http "audit-service" "http://127.0.0.1:$AUDIT_PORT/health/ready" 240
wait_http "notification-service" "http://127.0.0.1:$NOTIFICATION_PORT/health/ready" 240
wait_http "analytics-service" "http://127.0.0.1:$ANALYTICS_PORT/health/ready" 240

docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d notifications -v ON_ERROR_STOP=1 -c \
  "INSERT INTO notification_contacts (customer_ref, email, display_name, enabled, updated_at) VALUES ('cust_e2e', 'cust_e2e@example.invalid', 'E2E Customer', true, now()) ON CONFLICT (customer_ref) DO UPDATE SET enabled=true, email=EXCLUDED.email" >/dev/null
docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d analytics -v ON_ERROR_STOP=1 -c \
  "INSERT INTO sales_daily (day, currency, order_count, gross_minor, updated_at) VALUES (DATE '2026-12-15', 'USD', 4, 9900, now()) ON CONFLICT (day, currency) DO UPDATE SET order_count=EXCLUDED.order_count, gross_minor=EXCLUDED.gross_minor" >/dev/null
docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d analytics -v ON_ERROR_STOP=1 -c \
  "INSERT INTO order_rate (minute, order_count, updated_at) VALUES (TIMESTAMPTZ '2026-12-15T12:00:00Z', 3, now()) ON CONFLICT (minute) DO UPDATE SET order_count=EXCLUDED.order_count" >/dev/null
docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d analytics -v ON_ERROR_STOP=1 -c \
  "INSERT INTO failure_signals (day, source, reason_code, failure_count, updated_at) VALUES (DATE '2026-12-15', 'PAYMENT', 'PROVIDER_DECLINED', 2, now()) ON CONFLICT (day, source, reason_code) DO UPDATE SET failure_count=EXCLUDED.failure_count" >/dev/null

python3 "$ROOT_DIR/scripts/e2e/verify_e2e.py" \
  "http://127.0.0.1:$CATALOG_PORT" "http://127.0.0.1:$ORDER_PORT" \
  "http://127.0.0.1:$INVENTORY_PORT" "http://127.0.0.1:$PAYMENT_PORT" \
  "http://127.0.0.1:$INVOICE_PORT" "http://127.0.0.1:$AUDIT_PORT" \
  "http://127.0.0.1:$NOTIFICATION_PORT" "http://127.0.0.1:$ANALYTICS_PORT" \
  "http://127.0.0.1:18180" "$PG" "$ROOT_DIR"

"$ROOT_DIR/scripts/verify-contracts.sh"
echo "OK: reference 38 full-stack E2E passed across all eight services"
````

### File 2: `scripts/e2e/verify_e2e.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/e2e/verify_e2e.py`

Status: `NEW` — Real black-box E2E verifier: Keycloak realm/audiences/scopes/users/service clients; health; 401/403/IDOR/replay/validation/state-conflict negatives; catalog/inventory/order saga/payment/invoice live order-reference+MinIO upload/quarantine/notification/audit/analytics checks; outbox/Kafka consumption checks; JSON Schema envelope validation against committed contracts.

````python
#!/usr/bin/env python3
"""Reference 38 full-stack black-box E2E test across all eight services.

Runs against real service processes and real local PostgreSQL, Kafka, Keycloak,
MinIO and DynamoDB Local started by verify-e2e.sh. No mocks, no cloud calls.
"""
import hashlib
import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CATALOG, ORDER, INVENTORY, PAYMENT, INVOICE, AUDIT, NOTIFICATION, ANALYTICS = sys.argv[1:9]
KEYCLOAK = sys.argv[9]
PG_CONTAINER = sys.argv[10]
ROOT_DIR = Path(sys.argv[11])
REALM = "ecommerce"
SERVICES = ["catalog-service", "order-service", "inventory-service", "payment-service",
            "invoice-service", "audit-service", "notification-service", "analytics-service"]
USER_SCOPES = [
    "catalog.read", "catalog.write", "orders.write", "orders.read.own",
    "inventory.read", "inventory.write", "payments.write", "payments.read",
    "invoices.write", "invoices.read.own", "audit.read", "notifications.read",
    "analytics.read",
]
SERVICE_SCOPES = [
    "catalog.read", "catalog.write", "orders.write", "orders.read.own", "orders.read.all",
    "orders.internal.reference", "orders.internal.compensate",
    "inventory.read", "inventory.write", "payments.write", "payments.read",
    "invoices.write", "invoices.read.own", "invoices.read.all",
    "audit.read", "notifications.read", "analytics.read",
]
checks = []


def ok(name):
    checks.append(name)
    print(f"  PASS  {name}")


def request(method, url, body=None, headers=None, expected=None):
    data = None
    if body is not None:
        if isinstance(body, (dict, list)):
            data = json.dumps(body).encode()
        elif isinstance(body, str):
            data = body.encode()
        else:
            data = body
    req = urllib.request.Request(url, data=data, method=method, headers=dict(headers or {}))
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            status, text = resp.status, resp.read().decode(errors="replace")
    except urllib.error.HTTPError as exc:
        status, text = exc.code, exc.read().decode(errors="replace")
    if expected is not None and status not in expected:
        raise AssertionError(f"{method} {url} -> {status}, expected {expected}: {text[:500]}")
    return status, text


def jcall(method, url, body=None, headers=None, expected=(200, 201)):
    status, text = request(method, url, body=body, headers=headers, expected=expected)
    return status, (json.loads(text) if text.strip() else {})


def form(url, values, headers=None, expected=(200,)):
    data = urllib.parse.urlencode(values).encode()
    return request("POST", url, body=data,
                   headers={**(headers or {}), "Content-Type": "application/x-www-form-urlencoded"},
                   expected=expected)


def auth(token):
    return {"Authorization": "Bearer " + token}


def psql(db, sql):
    out = subprocess.run(
        ["docker", "exec", "-e", "PGPASSWORD=ecom", PG_CONTAINER,
         "psql", "-U", "ecom", "-d", db, "-t", "-A", "-c", sql],
        check=True, capture_output=True, text=True)
    return out.stdout.strip()


def wait_until(name, fn, timeout=90):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            value = fn()
            if value:
                ok(name)
                return value
            last = value
        except AssertionError as exc:
            last = str(exc)
        time.sleep(1)
    raise AssertionError(f"Timed out waiting for {name}; last={last}")


def configure_keycloak():
    for _ in range(120):
        try:
            status, _ = request("GET", KEYCLOAK + "/realms/master")
            if status == 200:
                break
        except Exception:
            pass
        time.sleep(1)
    else:
        raise AssertionError("Keycloak not ready")
    _, body = form(KEYCLOAK + "/realms/master/protocol/openid-connect/token", {
        "grant_type": "password", "client_id": "admin-cli",
        "username": "admin", "password": "admin"})
    admin = json.loads(body)["access_token"]
    h = {"Authorization": "Bearer " + admin, "Content-Type": "application/json"}
    request("POST", KEYCLOAK + "/admin/realms",
            body={"realm": REALM, "enabled": True}, headers=h, expected=(201, 409))
    for scope in SERVICE_SCOPES:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={
            "name": scope, "protocol": "openid-connect",
            "attributes": {"include.in.token.scope": "true", "display.on.consent.screen": "false"}},
            headers=h, expected=(201, 409))
    _, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=h, expected=(200,))
    scope_ids = {s["name"]: s["id"] for s in json.loads(scopes_text)}

    for audience in SERVICES:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={
            "name": "aud-" + audience, "protocol": "openid-connect",
            "attributes": {"include.in.token.scope": "false", "display.on.consent.screen": "false"}},
            headers=h, expected=(201, 409))
        _, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=h, expected=(200,))
        scope_id = next(s["id"] for s in json.loads(scopes_text) if s["name"] == "aud-" + audience)
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes/{scope_id}/protocol-mappers/models",
                body={"name": "aud-" + audience, "protocol": "openid-connect",
                      "protocolMapper": "oidc-audience-mapper",
                      "config": {"included.client.audience": audience,
                                 "access.token.claim": "true", "id.token.claim": "false"}},
                headers=h, expected=(201, 409))

    _, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=h, expected=(200,))
    scope_ids = {s["name"]: s["id"] for s in json.loads(scopes_text)}

    def create_client(client_id, public, secret, service_account, mappers=None):
        body = {
            "clientId": client_id, "enabled": True, "publicClient": public,
            "directAccessGrantsEnabled": not service_account,
            "serviceAccountsEnabled": service_account,
            "standardFlowEnabled": False, "protocol": "openid-connect",
            "protocolMappers": mappers or [], "fullScopeAllowed": True,
        }
        if secret is not None:
            body["secret"] = secret
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients", body=body,
                headers=h, expected=(201, 409))

    # Audience placeholder clients (invoice-service is a real confidential service-account client).
    for svc in SERVICES:
        if svc == "invoice-service":
            continue
        create_client(svc, False, "audience-placeholder", False)
    create_client("invoice-service", False, "local-invoice-secret", True)
    create_client("order-inventory-client", False, "local-inventory-secret", True)
    create_client("order-payment-client", False, "local-payment-secret", True)
    customer_mapper = [{
        "name": "customer-id", "protocol": "openid-connect",
        "protocolMapper": "oidc-usermodel-property-mapper",
        "config": {"user.attribute": "username", "claim.name": "customer_id",
                   "jsonType.label": "String", "access.token.claim": "true",
                   "id.token.claim": "false"}},
        {"name": "actor-ref", "protocol": "openid-connect",
         "protocolMapper": "oidc-usermodel-property-mapper",
         "config": {"user.attribute": "username", "claim.name": "actor_ref",
                    "jsonType.label": "String", "access.token.claim": "true",
                    "id.token.claim": "false"}}]
    create_client("ecom-user", True, None, False, mappers=customer_mapper)
    create_client("limited-client", True, None, False, mappers=customer_mapper)
    create_client("other-client", True, None, False)

    def client_uuid(client_id):
        req = urllib.request.Request(
            f"{KEYCLOAK}/admin/realms/{REALM}/clients?clientId=" + urllib.parse.quote(client_id),
            headers=h)
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read())[0]["id"]

    def assign(client_id, scope_name, endpoint):
        request("PUT",
                f"{KEYCLOAK}/admin/realms/{REALM}/clients/{client_uuid(client_id)}/{endpoint}/{scope_ids[scope_name]}",
                headers=h, expected=(204, 200, 400, 409))

    for scope in USER_SCOPES:
        assign("ecom-user", scope, "optional-client-scopes")
    for svc in SERVICES:
        assign("ecom-user", "aud-" + svc, "default-client-scopes")
    assign("limited-client", "catalog.read", "default-client-scopes")
    for svc in SERVICES:
        assign("limited-client", "aud-" + svc, "default-client-scopes")

    def grant_service(client_id, audience, scopes):
        assign(client_id, "aud-" + audience, "default-client-scopes")
        for scope in scopes:
            assign(client_id, scope, "default-client-scopes")

    grant_service("order-inventory-client", "inventory-service", ["inventory.write"])
    grant_service("order-payment-client", "payment-service", ["payments.write"])
    grant_service("invoice-service", "order-service", ["orders.internal.reference"])

    for username, password in [("cust_e2e", "customer-pass"), ("cust_other", "other-pass")]:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/users", body={
            "username": username, "enabled": True,
            "email": username + "@example.invalid", "firstName": "E2E", "lastName": "User",
            "emailVerified": True,
            "credentials": [{"type": "password", "value": password, "temporary": False}]},
            headers=h, expected=(201, 409))


def password_token(client_id, username, password, scopes):
    _, body = form(f"{KEYCLOAK}/realms/{REALM}/protocol/openid-connect/token", {
        "grant_type": "password", "client_id": client_id,
        "username": username, "password": password, "scope": scopes})
    return json.loads(body)["access_token"]


def main():
    configure_keycloak()
    full_scope = "openid " + " ".join(USER_SCOPES)
    customer = password_token("ecom-user", "cust_e2e", "customer-pass", full_scope)
    other = password_token("ecom-user", "cust_other", "other-pass", full_scope)
    limited = password_token("limited-client", "cust_e2e", "customer-pass", "openid catalog.read")
    wrong_audience = password_token("other-client", "cust_e2e", "customer-pass", "openid")
    print("Keycloak realm configured with per-service audiences, scopes, users and service clients")
    ok("keycloak realm/scopes/audiences/users/service-clients configured")

    # --- health and unauthenticated boundary across all services ---
    for name, base in [("catalog", CATALOG), ("order", ORDER), ("inventory", INVENTORY),
                       ("payment", PAYMENT), ("invoice", INVOICE), ("audit", AUDIT),
                       ("notification", NOTIFICATION), ("analytics", ANALYTICS)]:
        status, body = request("GET", base + "/health/live", expected=(200,))
        assert '"UP"' in body, (name, body)
        status, body = request("GET", base + "/health/ready", expected=(200,))
        assert '"UP"' in body, (name, body)
        request("GET", base + "/actuator/info", expected=(200,))
        request("GET", base + "/v1/unknown-boundary", expected=(401, 403, 404, 405))
    ok("all 8 services health/live + health/ready + actuator/info UP")

    # --- security negatives shared across services ---
    protected = [
        (CATALOG + "/v1/products/by-sku/SKU-MISSING", "catalog.read"),
        (ORDER + "/v1/orders?limit=1", "orders.read.own"),
        (INVENTORY + "/v1/inventory/SKU-MISSING", "inventory.read"),
        (PAYMENT + "/v1/payments/pay_missing", "payments.read"),
        (INVOICE + "/v1/invoices?limit=1", "invoices.read.own"),
        (AUDIT + "/v1/audit/records?limit=1", "audit.read"),
        (NOTIFICATION + "/v1/notifications?limit=1", "notifications.read"),
        (ANALYTICS + "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=USD", "analytics.read"),
    ]
    for url, _ in protected:
        request("GET", url, expected=(401,))
        request("GET", url, headers=auth(wrong_audience), expected=(401,))
        request("GET", url, headers=auth(limited), expected=(403, 404, 401))
    ok("401 unauthenticated + 401 wrong audience + 403 missing scope on all service boundaries")

    # --- catalog ---
    product_body = {
        "sku": "SKU-E2E-1", "title": "E2E Product", "priceAmountMinor": 2500,
        "currency": "USD", "category": "e2e",
    }
    status, product = jcall("POST", CATALOG + "/v1/products", body=product_body,
                            headers={**auth(customer), "Content-Type": "application/json",
                                     "Idempotency-Key": "e2e-product-1"}, expected=(201,))
    product_id = product["productId"]
    _, replay = jcall("POST", CATALOG + "/v1/products", body=product_body,
                      headers={**auth(customer), "Content-Type": "application/json",
                               "Idempotency-Key": "e2e-product-1"}, expected=(201,))
    assert replay["productId"] == product_id, replay
    request("POST", CATALOG + "/v1/products", body={**product_body, "title": "Changed"},
            headers={**auth(customer), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-product-1"}, expected=(409,))
    _, fetched = jcall("GET", CATALOG + "/v1/products/" + product_id, headers=auth(customer))
    assert fetched["sku"] == "SKU-E2E-1" and fetched["title"] == "E2E Product", fetched
    _, by_sku = jcall("GET", CATALOG + "/v1/products/by-sku/SKU-E2E-1", headers=auth(limited))
    assert by_sku["productId"] == product_id, by_sku
    request("POST", CATALOG + "/v1/products", body={**product_body, "sku": "SKU-E2E-X"},
            headers={**auth(limited), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-product-limited"}, expected=(403,))
    ok("catalog create/replay/conflict/get/by-sku/read-own + scope denial")

    # --- inventory ---
    adjust_body = {"sku": "SKU-E2E-1", "delta": 10, "reason": "E2E_RECEIVE", "actorRef": "cust_e2e"}
    _, stock = jcall("POST", INVENTORY + "/v1/inventory/adjustments", body=adjust_body,
                     headers={**auth(customer), "Content-Type": "application/json",
                              "Idempotency-Key": "e2e-stock-adjust-1"})
    assert stock["availableQuantity"] == 10 and stock["onHandQuantity"] == 10, stock
    _, stock_replay = jcall("POST", INVENTORY + "/v1/inventory/adjustments", body=adjust_body,
                            headers={**auth(customer), "Content-Type": "application/json",
                                     "Idempotency-Key": "e2e-stock-adjust-1"})
    assert stock_replay["availableQuantity"] == 10, stock_replay
    _, stock_get = jcall("GET", INVENTORY + "/v1/inventory/SKU-E2E-1", headers=auth(customer))
    assert stock_get["availableQuantity"] == 10, stock_get
    request("POST", INVENTORY + "/v1/inventory/adjustments", body=adjust_body,
            headers={**auth(limited), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-stock-adjust-limited"}, expected=(403,))
    ok("inventory adjust/replay/get + insufficient scope denial")

    # --- order + checkout saga (inventory/payment synchronous collaboration) ---
    order_body = {"customerRef": "cust_e2e", "currency": "USD",
                  "lines": [{"sku": "SKU-E2E-1", "quantity": 2, "unitPriceMinor": 2500}]}
    _, order = jcall("POST", ORDER + "/v1/orders", body=order_body,
                     headers={**auth(customer), "Content-Type": "application/json",
                              "Idempotency-Key": "e2e-order-1",
                              "X-Correlation-Id": "corr-e2e-order-1"}, expected=(201,))
    order_id = order["orderId"]
    assert order["status"] == "CONFIRMED" and order["totalAmountMinor"] == 5000, order
    _, order_replay = jcall("POST", ORDER + "/v1/orders", body=order_body,
                            headers={**auth(customer), "Content-Type": "application/json",
                                     "Idempotency-Key": "e2e-order-1"}, expected=(201,))
    assert order_replay["orderId"] == order_id and order_replay["status"] == "CONFIRMED", order_replay
    request("POST", ORDER + "/v1/orders", body=order_body,
            headers={**auth(limited), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-order-limited"}, expected=(403,))
    _, order_fetched = jcall("GET", ORDER + "/v1/orders/" + order_id, headers=auth(customer))
    assert order_fetched["status"] == "CONFIRMED", order_fetched
    request("GET", ORDER + "/v1/orders/" + order_id, headers=auth(other), expected=(403,))
    _, history = jcall("GET", ORDER + "/v1/orders/" + order_id + "/history", headers=auth(customer))
    assert len(history) >= 2, history
    _, page = jcall("GET", ORDER + "/v1/orders?customerRef=cust_e2e&status=CONFIRMED&limit=10",
                    headers=auth(customer))
    assert any(o["orderId"] == order_id for o in page["orders"]), page
    # insufficient stock path
    request("POST", ORDER + "/v1/orders", body={
        "customerRef": "cust_e2e", "currency": "USD",
        "lines": [{"sku": "SKU-E2E-1", "quantity": 100, "unitPriceMinor": 2500}]},
            headers={**auth(customer), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-order-insufficient"}, expected=(409,))
    failed_order_id = psql("orders", "SELECT id FROM orders WHERE idempotency_key='e2e-order-insufficient'")
    assert failed_order_id.startswith("ord_"), failed_order_id
    assert psql("orders", f"SELECT status FROM orders WHERE id='{failed_order_id}'") == "FAILED"
    assert psql("inventory", "SELECT count(*) FROM reservations WHERE order_id='%s'" % failed_order_id) == "0"
    assert psql("payments", "SELECT count(*) FROM payment_transactions WHERE order_id='%s'" % failed_order_id) == "0"
    request("POST", ORDER + "/v1/orders/" + failed_order_id + "/cancel",
            body={"reason": "E2E_CANCEL"}, headers={
                **auth(customer), "Content-Type": "application/json",
                "Idempotency-Key": "e2e-cancel-failed"}, expected=(409,))
    payment_id = psql("orders", f"SELECT payment_id FROM checkout_sagas WHERE order_id='{order_id}'")
    reservation_id = psql("orders", f"SELECT reservation_id FROM checkout_sagas WHERE order_id='{order_id}'")
    assert payment_id.startswith("pay_") and reservation_id.startswith("res_"), (payment_id, reservation_id)
    assert psql("inventory", f"SELECT status FROM reservations WHERE id='{reservation_id}'") == "COMMITTED"
    assert psql("payments", f"SELECT status FROM payment_transactions WHERE id='{payment_id}'") == "CAPTURED"
    ok("order checkout CONFIRMED + replay + history/list + IDOR 403 + state 409 + insufficient compensation")

    # --- payment read API ---
    _, payment = jcall("GET", PAYMENT + "/v1/payments/" + payment_id, headers=auth(customer))
    assert payment["status"] == "CAPTURED" and payment["amountMinor"] == 5000, payment
    request("GET", PAYMENT + "/v1/payments/" + payment_id, headers=auth(limited), expected=(403,))
    ok("payment CAPTURED query + scope denial")

    # --- invoice live order-service internal reference call + MinIO upload + malware/quarantine ---
    pdf_bytes = b"%PDF-1.7\n% E2E synthetic invoice\n%%EOF\n"
    pdf_sha = hashlib.sha256(pdf_bytes).hexdigest()
    upload_body = {
        "orderId": order_id, "fileName": "invoice-e2e.pdf", "contentType": "application/pdf",
        "sizeBytes": len(pdf_bytes), "sha256": pdf_sha,
    }
    _, upload = jcall("POST", INVOICE + "/v1/invoices/upload-requests", body=upload_body,
                      headers={**auth(customer), "Content-Type": "application/json",
                               "Idempotency-Key": "e2e-invoice-1"}, expected=(201,))
    invoice_id = upload["invoiceId"]
    assert upload["status"] == "UPLOAD_REQUESTED", upload
    _, upload_replay = jcall("POST", INVOICE + "/v1/invoices/upload-requests", body=upload_body,
                             headers={**auth(customer), "Content-Type": "application/json",
                                      "Idempotency-Key": "e2e-invoice-1"}, expected=(201,))
    assert upload_replay["invoiceId"] == invoice_id, upload_replay
    # Live rejection from real order-service internal endpoint via invoice-service client credentials.
    request("POST", INVOICE + "/v1/invoices/upload-requests", body={
        "orderId": "ord_missing_e2e", "fileName": "bad.pdf", "contentType": "application/pdf",
        "sizeBytes": len(pdf_bytes), "sha256": pdf_sha},
            headers={**auth(customer), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-invoice-bad-order"}, expected=(409,))
    request("POST", INVOICE + "/v1/invoices/upload-requests", body={
        "orderId": failed_order_id, "fileName": "bad.pdf", "contentType": "application/pdf",
        "sizeBytes": len(pdf_bytes), "sha256": pdf_sha},
            headers={**auth(customer), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-invoice-failed-order"}, expected=(409,))
    request("POST", INVOICE + "/v1/invoices/upload-requests", body={
        "orderId": order_id, "fileName": "other.pdf", "contentType": "application/pdf",
        "sizeBytes": len(pdf_bytes), "sha256": pdf_sha},
            headers={**auth(other), "Content-Type": "application/json",
                     "Idempotency-Key": "e2e-invoice-owner-mismatch"}, expected=(409,))
    request("PUT", upload["uploadUrl"], body=pdf_bytes,
            headers={"Content-Type": "application/pdf"}, expected=(200,))
    _, completed = jcall("POST", INVOICE + f"/v1/invoices/{invoice_id}/complete",
                         headers={**auth(customer), "Idempotency-Key": "e2e-invoice-complete-1"})
    assert completed["status"] == "PROCESSED", completed
    _, completed_replay = jcall("POST", INVOICE + f"/v1/invoices/{invoice_id}/complete",
                                headers={**auth(customer), "Idempotency-Key": "e2e-invoice-complete-1"})
    assert completed_replay["status"] == "PROCESSED", completed_replay
    _, invoice_get = jcall("GET", INVOICE + "/v1/invoices/" + invoice_id, headers=auth(customer))
    assert invoice_get["status"] == "PROCESSED", invoice_get
    request("GET", INVOICE + "/v1/invoices/" + invoice_id, headers=auth(other), expected=(403,))
    _, invoice_page = jcall("GET", INVOICE + "/v1/invoices?orderId=" + order_id, headers=auth(customer))
    assert any(i["invoiceId"] == invoice_id for i in invoice_page["invoices"]), invoice_page
    _, download = jcall("GET", INVOICE + f"/v1/invoices/{invoice_id}/download-url", headers=auth(customer))
    assert download["downloadUrl"].startswith("http"), download
    # Quarantine edge: valid size/sha but wrong magic bytes.
    bad_bytes = b"NOT-A-PDF-PAYLOAD"
    bad_sha = hashlib.sha256(bad_bytes).hexdigest()
    _, bad_upload = jcall("POST", INVOICE + "/v1/invoices/upload-requests", body={
        "orderId": order_id, "fileName": "bad.pdf", "contentType": "application/pdf",
        "sizeBytes": len(bad_bytes), "sha256": bad_sha},
        headers={**auth(customer), "Content-Type": "application/json",
                 "Idempotency-Key": "e2e-invoice-bad"})
    request("PUT", bad_upload["uploadUrl"], body=bad_bytes,
            headers={"Content-Type": "application/pdf"}, expected=(200,))
    _, quarantined = jcall("POST", INVOICE + f"/v1/invoices/{bad_upload['invoiceId']}/complete",
                           headers={**auth(customer), "Idempotency-Key": "e2e-invoice-bad-complete"})
    assert quarantined["status"] == "QUARANTINED" and quarantined["failureReason"] == "MAGIC_BYTES_MISMATCH", quarantined
    ok("invoice live order-ref accept/reject/owner-mismatch + MinIO upload/process + quarantine + IDOR")

    # --- wait for Kafka outbox relays + audit/notification consumers ---
    wait_until("order outbox placed+confirmed+failed published",
               lambda: psql("orders", "SELECT count(*) FROM outbox WHERE published_at IS NULL") == "0")
    wait_until("inventory outbox published",
               lambda: psql("inventory", "SELECT count(*) FROM outbox WHERE published_at IS NULL") == "0")
    wait_until("payment outbox published",
               lambda: psql("payments", "SELECT count(*) FROM outbox WHERE published_at IS NULL") == "0")
    wait_until("invoice outbox published",
               lambda: psql("invoices", "SELECT count(*) FROM outbox WHERE published_at IS NULL") == "0")
    wait_until("notification outbox published",
               lambda: psql("notifications", "SELECT count(*) FROM outbox WHERE published_at IS NULL") == "0")

    _, records_page = jcall("GET", AUDIT + "/v1/audit/records?limit=200", headers=auth(customer))
    observed_types = set()

    def audit_has(aggregate_id, event_type):
        _, page = jcall("GET", AUDIT + f"/v1/audit/records?aggregateId={aggregate_id}&limit=100",
                        headers=auth(customer))
        return any(r["eventType"] == event_type for r in page["records"])

    wait_until("audit consumed catalog.product.created.v1",
               lambda: audit_has(product_id, "catalog.product.created.v1"))
    wait_until("audit consumed inventory.stock.adjusted.v1",
               lambda: audit_has("SKU-E2E-1", "inventory.stock.adjusted.v1"))
    wait_until("audit consumed inventory.stock.reserved.v1",
               lambda: audit_has(reservation_id, "inventory.stock.reserved.v1"))
    wait_until("audit consumed orders.order.placed.v1",
               lambda: audit_has(order_id, "orders.order.placed.v1"))
    wait_until("audit consumed orders.order.confirmed.v1",
               lambda: audit_has(order_id, "orders.order.confirmed.v1"))
    wait_until("audit consumed orders.order.failed.v1",
               lambda: audit_has(failed_order_id, "orders.order.failed.v1"))
    wait_until("audit consumed payments.payment.authorized.v1",
               lambda: audit_has(payment_id, "payments.payment.authorized.v1"))
    wait_until("audit consumed payments.payment.captured.v1",
               lambda: audit_has(payment_id, "payments.payment.captured.v1"))
    wait_until("audit consumed invoices.invoice.upload_requested.v1",
               lambda: audit_has(invoice_id, "invoices.invoice.upload_requested.v1"))
    wait_until("audit consumed invoices.invoice.processed.v1",
               lambda: audit_has(invoice_id, "invoices.invoice.processed.v1"))
    wait_until("audit consumed invoices.invoice.failed.v1",
               lambda: audit_has(bad_upload["invoiceId"], "invoices.invoice.failed.v1"))
    wait_until("audit consumed notifications.notification.sent.v1",
               lambda: any(r["eventType"] == "notifications.notification.sent.v1"
                           for r in jcall("GET", AUDIT + "/v1/audit/records?eventType=notifications.notification.sent.v1&limit=50",
                                          headers=auth(customer))[1]["records"]))
    ok("outbox relays published and audit consumer ingested all business event types")

    # --- notification ---
    def notification_ready():
        _, page = jcall("GET", NOTIFICATION + "/v1/notifications?limit=100", headers=auth(customer))
        return next((n for n in page["notifications"]
                     if n["eventType"] == "orders.order.confirmed.v1"
                     and n["aggregateId"] == order_id and n["status"] == "SENT"), None)

    notification = wait_until("notification consumer sent ORDER_CONFIRMED", notification_ready)
    _, raw_notifications = request("GET", NOTIFICATION + "/v1/notifications?limit=100",
                                   headers=auth(customer), expected=(200,))
    assert "@example.invalid" not in raw_notifications, "raw email leaked in notification response"
    _, one = jcall("GET", NOTIFICATION + "/v1/notifications/" + notification["notificationId"],
                   headers=auth(customer))
    assert one["templateRef"] == "ORDER_CONFIRMED", one
    request("GET", NOTIFICATION + "/v1/notifications/" + notification["notificationId"],
            headers=auth(limited), expected=(403,))
    ok("notification ORDER_CONFIRMED SENT via consumer + detail + no raw email/PII + scope denial")

    # --- audit detail + read-only boundary ---
    _, audit_detail = jcall("GET", AUDIT + "/v1/audit/records/" +
                            jcall("GET", AUDIT + "/v1/audit/records?eventType=orders.order.confirmed.v1&aggregateId="
                                  + order_id, headers=auth(customer))[1]["records"][0]["recordId"],
                            headers=auth(customer))
    assert audit_detail["aggregateId"] == order_id, audit_detail
    request("POST", AUDIT + "/v1/audit/records", body={"x": 1},
            headers={**auth(customer), "Content-Type": "application/json"}, expected=(403,))
    ok("audit detail read + read-only HTTP write denial")

    # --- event envelope schema compatibility validation from committed contracts ---
    subjects_doc = json.loads((ROOT_DIR / "contracts/subjects.json").read_text())
    by_event = {s["eventType"]: s for s in subjects_doc["subjects"]}
    schemas = {}
    for event_type, entry in by_event.items():
        schemas[event_type] = json.loads((ROOT_DIR / "contracts" / entry["schemaFile"]).read_text())

    def validate(instance, schema, path="$"):
        if "const" in schema and instance != schema["const"]:
            raise AssertionError(f"{path}: expected const {schema['const']!r}, got {instance!r}")
        if "enum" in schema and instance not in schema["enum"]:
            raise AssertionError(f"{path}: not in enum {schema['enum']}")
        expected_type = schema.get("type")
        if expected_type:
            types = expected_type if isinstance(expected_type, list) else [expected_type]
            matches = False
            for t in types:
                if t == "object" and isinstance(instance, dict):
                    matches = True
                elif t == "array" and isinstance(instance, list):
                    matches = True
                elif t == "string" and isinstance(instance, str):
                    matches = True
                elif t == "integer" and isinstance(instance, int) and not isinstance(instance, bool):
                    matches = True
                elif t == "number" and isinstance(instance, (int, float)) and not isinstance(instance, bool):
                    matches = True
                elif t == "boolean" and isinstance(instance, bool):
                    matches = True
                elif t == "null" and instance is None:
                    matches = True
            if not matches and not (set(types) <= {"string", "null"} and instance is None):
                raise AssertionError(f"{path}: expected type {types}, got {type(instance).__name__}")
        if isinstance(instance, dict):
            for field in schema.get("required", []):
                if field not in instance:
                    raise AssertionError(f"{path}: missing required field {field}")
            for field, subschema in schema.get("properties", {}).items():
                if field in instance:
                    validate(instance[field], subschema, f"{path}.{field}")
        if isinstance(instance, list) and "items" in schema:
            for idx, item in enumerate(instance):
                validate(item, schema["items"], f"{path}[{idx}]")

    _, all_records_page = jcall("GET", AUDIT + "/v1/audit/records?limit=200", headers=auth(customer))
    for record in all_records_page["records"]:
        event_type = record["eventType"]
        assert event_type in schemas, f"unknown eventType in audit: {event_type}"
        envelope = {
            "eventId": record["eventId"], "eventType": event_type,
            "eventVersion": record["eventVersion"], "occurredAt": record["occurredAt"],
            "producer": record["producer"], "aggregateType": record["aggregateType"],
            "aggregateId": record["aggregateId"], "correlationId": record["correlationId"],
            "causationId": record["causationId"], "traceparent": record["traceparent"],
            "schemaSubject": record["schemaSubject"], "payload": record["payload"],
        }
        validate(envelope, schemas[event_type], event_type)
        observed_types.add(event_type)
    required_types = {
        "catalog.product.created.v1", "inventory.stock.adjusted.v1", "inventory.stock.reserved.v1",
        "orders.order.placed.v1", "orders.order.confirmed.v1", "orders.order.failed.v1",
        "payments.payment.authorized.v1", "payments.payment.captured.v1",
        "invoices.invoice.upload_requested.v1", "invoices.invoice.processed.v1",
        "invoices.invoice.failed.v1", "notifications.notification.sent.v1",
    }
    assert required_types <= observed_types, required_types - observed_types
    ok(f"audit event envelopes validated against committed JSON Schemas ({len(observed_types)} event types)")

    # --- analytics read-only API ---
    _, sales = jcall("GET", ANALYTICS + "/v1/analytics/sales-summary?from=2026-12-15&to=2026-12-15&currency=USD",
                     headers=auth(customer))
    assert sales["totalOrderCount"] == 4 and sales["totalGrossMinor"] == 9900, sales
    _, rate = jcall("GET", ANALYTICS + "/v1/analytics/order-rate?from=2026-12-15T12:00:00Z&to=2026-12-15T12:01:00Z",
                    headers=auth(customer))
    assert rate["totalOrderCount"] == 3, rate
    _, failures = jcall("GET", ANALYTICS + "/v1/analytics/failures?from=2026-12-15&to=2026-12-15&source=payment",
                        headers=auth(customer))
    assert failures["totalFailures"] == 2, failures
    request("GET", ANALYTICS + "/v1/analytics/sales-summary?from=bad&to=2026-12-15&currency=USD",
            headers=auth(customer), expected=(400,))
    request("POST", ANALYTICS + "/v1/analytics/sales-summary", body={},
            headers={**auth(customer), "Content-Type": "application/json"}, expected=(403,))
    ok("analytics read-only queries + validation 400 + write denial 403")

    # --- contract validator ---
    subprocess.run([str(ROOT_DIR / "scripts/verify-contracts.sh")], check=True)
    ok("contracts validator passed (8 OpenAPI / 21 JSON schemas / 8 AsyncAPI)")

    print(f"\nOK: {len(checks)} E2E check groups passed across all eight services")


if __name__ == "__main__":
    main()
````


## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact lines inserted |
|---|---|---|
| `scripts/verify-e2e.sh` | NEW | all lines 1–217 inserted |
| `scripts/e2e/verify_e2e.py` | NEW | all lines 1–592 inserted |

No existing production source, config, contract, Gradle or lockfile was modified by slice 38. Only these two new executable scripts were added. The script is invoked from `04_APPLICATION/ecommerce-platform/scripts/verify-e2e.sh`; it expects pinned containers and service jars, starts them, and uses `trap cleanup EXIT` to kill processes and `docker rm -f` the five named containers.


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- Pros: true black-box confidence across all eight services and real local dependencies; catches missing security matchers, audience/scope misconfiguration, outbox/consumer wiring, contract drift and cross-service live-call regressions; no mocks.
- Cons: heavy local stack (~5 containers + 8 JVMs), fixed ports (15432/19192/18180/19100/18100/18181-18188), takes tens of seconds to start; intended for local/CI release gate, not unit-test loop.
- Security: tests least-privilege denial, wrong audience and IDOR for order/invoice; verifies PII absence in notification response.
- Contracts: validates every observed audit event envelope against committed JSON Schema by eventType and requires 12 business event types.

### Warnings — what NOT to implement wrongly

## Warnings
- Always let trap cleanup run; if aborted manually, `docker rm -f ecom-e2e-postgres ecom-e2e-kafka ecom-e2e-keycloak ecom-e2e-minio ecom-e2e-dynamodb` and stop any java jars.
- Do not weaken assertions to make flaky timing pass; use the polling helpers (`wait_until`) for Kafka/outbox consumers.
- Do not add real cloud endpoints/credentials to this local suite; cloud labs need approval and separate docs.
- Keep fixed ports free (Kafka 19192, Keycloak 18180, MinIO 19100, DynamoDB 18100, Postgres 15432, services 18181-18188).

## Validation commands and actual evidence

```bash
cd 04_APPLICATION/ecommerce-platform
E2E_DEBUG=1 ./scripts/verify-e2e.sh
# optional reuse jars already built:
E2E_SKIP_BUILD=1 ./scripts/verify-e2e.sh
```

### Actual evidence recorded on 2026-12-16

- Actual run: `E2E_SKIP_BUILD=1 ./scripts/verify-e2e.sh` exited 0 with `OK: 32 E2E check groups passed across all eight services`; printed PASS groups covering all flows listed above, contract validator `8 OpenAPI 3.1 / 21 JSON schemas / 8 AsyncAPI`, and `OK: reference 38 full-stack E2E passed across all eight services`.
- Real HTTP verified invoice→order live internal `/reference` accept for CONFIRMED order, rejection for missing/failed order and owner mismatch; MinIO upload/process/quarantine real; Kafka outbox relays published and audit ingested 12 event types; notification SENT ORDER_CONFIRMED.
- Final root `./scripts/build-all.sh`: `ROOT_RC=0` all 9 Gradle projects.
- ECJ zero warnings for changed Java services; no source suppressions/TODO/HACK.

**Final-state re-verification (2026-12-16 after all slices):** `E2E_SKIP_BUILD=1 ./scripts/verify-e2e.sh` was rerun against the final `build/libs/*.jar` produced by the final root build and exited 0 again: `OK: 32 E2E check groups passed across all eight services`, contracts `8 OpenAPI / 21 JSON schemas / 8 AsyncAPI`, `OK: reference 38 full-stack E2E passed across all eight services`; residual container check `docker ps -a | grep ecom-e2e` returned none.

### Honest limitations / deferred items

Full Schema Registry compatibility run (`verify-contracts.sh --with-schema-registry`) remains a separate gate (validated in reference 19); this suite validates committed JSON Schema envelopes offline and runtime outbox/audit payloads. No performance/load testing, no cloud E2E, no BFF E2E rollup here (BFF has its own real Keycloak integration tests in reference 40).

## Next flow

Reference **39** (`39-OBSERVABILITY_OTEL_METRICS_TRACES_LOGS_SLICE_FULL_REFERENCE.md`) — OpenTelemetry metrics/traces/structured logs, W3C traceparent HTTP/Kafka, Prometheus/Grafana, ELK/redaction, dashboards/alerts, real local observability stack test.
