#!/usr/bin/env bash
set -euo pipefail

# Real local full-HTTP checkout saga verification (reference 28).
# Starts pinned Keycloak + PostgreSQL 18.7 + three real service jars, runs success and
# compensation flows over HTTP, asserts PostgreSQL/outbox state, then tears down everything.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KEYCLOAK_IMAGE="quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406"
POSTGRES_IMAGE="postgres:18.7"
WORK_DIR="$(mktemp -d)"
ORDER_PID=""
INV_PID=""
PAY_PID=""

cleanup() {
  set +e
  for pid in "$ORDER_PID" "$INV_PID" "$PAY_PID"; do
    [[ -n "$pid" ]] && kill "$pid" 2>/dev/null
  done
  sleep 1
  for pid in "$ORDER_PID" "$INV_PID" "$PAY_PID"; do
    [[ -n "$pid" ]] && kill -9 "$pid" 2>/dev/null
  done
  if [[ "${SAGA_DEBUG:-0}" == "1" && -d "$WORK_DIR" ]]; then
    for log in "$WORK_DIR"/*.log; do echo "===== $log"; tail -80 "$log"; done
  fi
  docker rm -f ecom-saga-keycloak ecom-saga-postgres >/dev/null 2>&1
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

start_service() {
  local service="$1" port="$2" log="$3"; shift 3
  local jar
  jar="$(find "$ROOT_DIR/services/$service/build/libs" -maxdepth 1 -name '*.jar' ! -name '*-plain.jar' | head -1)"
  if [[ -z "$jar" ]]; then echo "Missing jar for $service; run build first" >&2; exit 1; fi
  env SERVER_PORT="$port" OUTBOX_INITIAL_DELAY_MS=3600000 "$@" \
    java -jar "$jar" >"$log" 2>&1 &
  echo $!
}

if [[ "${SAGA_SKIP_BUILD:-0}" != "1" ]]; then
  for svc in inventory-service payment-service order-service; do
    (cd "$ROOT_DIR/services/$svc" && ./gradlew --no-daemon --console=plain bootJar >/dev/null)
  done
fi

docker rm -f ecom-saga-keycloak ecom-saga-postgres >/dev/null 2>&1 || true
docker run -d --name ecom-saga-keycloak -p 127.0.0.1:18081:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  "$KEYCLOAK_IMAGE" start-dev >/dev/null
docker run -d --name ecom-saga-postgres -p 127.0.0.1:15432:5432 \
  -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom \
  "$POSTGRES_IMAGE" >/dev/null

for ((i=1; i<=120; i++)); do
  if docker exec ecom-saga-postgres pg_isready -U ecom >/dev/null 2>&1; then break; fi
  sleep 1
done
for db in orders inventory payments; do
  docker exec -e PGPASSWORD=ecom ecom-saga-postgres \
    psql -U ecom -d ecom -c "CREATE DATABASE $db" >/dev/null
done
wait_http "Keycloak" "http://127.0.0.1:18081/realms/master" 120

OAUTH_ISSUER="http://127.0.0.1:18081/realms/ecommerce"
INV_PID=$(start_service inventory-service 18091 "$WORK_DIR/inventory.log" \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/inventory DB_USERNAME=ecom DB_PASSWORD=ecom \
  OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=inventory-service)
PAY_PID=$(start_service payment-service 18092 "$WORK_DIR/payment.log" \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/payments DB_USERNAME=ecom DB_PASSWORD=ecom \
  OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=payment-service \
  PAYMENT_WEBHOOK_SECRET=local-synthetic-webhook-secret)

wait_http "inventory-service" "http://127.0.0.1:18091/health/ready" 180
wait_http "payment-service" "http://127.0.0.1:18092/health/ready" 180

# Seed deterministic stock for the saga test after Flyway migrations exist.
docker exec -e PGPASSWORD=ecom ecom-saga-postgres psql -U ecom -d inventory -v ON_ERROR_STOP=1 -c \
  "INSERT INTO stock_items (sku, on_hand_quantity, reserved_quantity, version, updated_at) VALUES ('SKU-SAGA-1', 10, 0, 0, now()) ON CONFLICT (sku) DO UPDATE SET on_hand_quantity=10, reserved_quantity=0, version=0" >/dev/null

ORDER_COMMON=(
  DB_URL=jdbc:postgresql://127.0.0.1:15432/orders DB_USERNAME=ecom DB_PASSWORD=ecom
  OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=order-service
  CHECKOUT_SAGA_ENABLED=true
  INVENTORY_BASE_URL=http://127.0.0.1:18091
  PAYMENT_BASE_URL=http://127.0.0.1:18092
  SAGA_TOKEN_URI="$OAUTH_ISSUER/protocol/openid-connect/token"
  SAGA_INVENTORY_CLIENT_ID=order-inventory-client
  SAGA_INVENTORY_CLIENT_SECRET=local-inventory-secret
  SAGA_INVENTORY_SCOPE="inventory.write aud-inventory-service"
  SAGA_PAYMENT_CLIENT_ID=order-payment-client
  SAGA_PAYMENT_CLIENT_SECRET=local-payment-secret
  SAGA_PAYMENT_SCOPE="payments.write aud-payment-service"
)
ORDER_PID=$(start_service order-service 18093 "$WORK_DIR/order-success.log" \
  "${ORDER_COMMON[@]}" CHECKOUT_PAYMENT_METHOD_TOKEN=tok_saga_approved)
wait_http "order-service success" "http://127.0.0.1:18093/health/ready" 180
python3 "$ROOT_DIR/scripts/verify_checkout_saga.py" \
  http://127.0.0.1:18081 http://127.0.0.1:18093 http://127.0.0.1:18091 http://127.0.0.1:18092 ecom-saga-postgres >"$WORK_DIR/success.log"
cat "$WORK_DIR/success.log"

# Restart only order-service with deterministic declined synthetic token to test compensation.
kill "$ORDER_PID"; wait "$ORDER_PID" 2>/dev/null || true; ORDER_PID=""
ORDER_PID=$(start_service order-service 18093 "$WORK_DIR/order-decline.log" "${ORDER_COMMON[@]}" CHECKOUT_PAYMENT_METHOD_TOKEN=tok_declined)
wait_http "order-service decline" "http://127.0.0.1:18093/health/ready" 180
# Keycloak configuration is idempotent (409 accepted for existing realm/client/scope/user).
python3 - "$ROOT_DIR" <<'PY'
import importlib.util, sys
from pathlib import Path
root = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("saga_verify", root / "scripts/verify_checkout_saga.py")
mod = importlib.util.module_from_spec(spec)
sys.argv = [str(root / "scripts/verify_checkout_saga.py")]
spec.loader.exec_module(mod)
mod.configure_keycloak()
token = mod.customer_token()
mod.decline_flow(token)
mod.insufficient_flow(token)
PY
echo "OK: real HTTP checkout saga success, payment-declined compensation and insufficient-stock flows passed"
