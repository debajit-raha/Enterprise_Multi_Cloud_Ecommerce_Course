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
