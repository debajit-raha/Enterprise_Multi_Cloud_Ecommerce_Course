#!/usr/bin/env bash
set -euo pipefail

# Reference 41: real local service client-credentials least-privilege, internal endpoint
# deny matrix, audit actor evidence and secret rotation test against Keycloak + order-service.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$(mktemp -d)"
ORDER_PID=""
KEYCLOAK_IMAGE="quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406"
POSTGRES_IMAGE="postgres:18.7"

cleanup() {
  set +e
  if [[ -n "$ORDER_PID" ]]; then kill "$ORDER_PID" 2>/dev/null; sleep 1; kill -9 "$ORDER_PID" 2>/dev/null; fi
  docker rm -f ecom-ccauth-keycloak ecom-ccauth-postgres >/dev/null 2>&1
  rm -rf "$WORK"
}
trap cleanup EXIT

wait_http() {
  local name="$1" url="$2" attempts="${3:-120}"
  for ((i=1; i<=attempts; i++)); do
    if curl -fsS "$url" >/dev/null 2>&1; then return 0; fi
    sleep 1
  done
  echo "Timed out waiting for $name at $url" >&2; return 1
}

if [[ "${CCAUTH_SKIP_BUILD:-0}" != "1" ]]; then
  (cd "$ROOT_DIR/services/order-service" && ./gradlew --no-daemon --console=plain bootJar >/dev/null)
fi

for c in ecom-ccauth-keycloak ecom-ccauth-postgres; do docker rm -f "$c" >/dev/null 2>&1 || true; done
docker run -d --name ecom-ccauth-keycloak -p 127.0.0.1:18185:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  "$KEYCLOAK_IMAGE" start-dev >/dev/null
docker run -d --name ecom-ccauth-postgres -p 127.0.0.1:15434:5432 \
  -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom "$POSTGRES_IMAGE" >/dev/null
for ((i=1; i<=120; i++)); do
  if docker exec ecom-ccauth-postgres pg_isready -U ecom >/dev/null 2>&1; then break; fi
  sleep 1
done
for ((i=1; i<=30; i++)); do
  if docker exec -e PGPASSWORD=ecom ecom-ccauth-postgres psql -U ecom -d ecom -c "CREATE DATABASE orders" >/dev/null 2>&1; then break; fi
  sleep 1
done
wait_http "Keycloak" "http://127.0.0.1:18185/realms/master" 150

JAR="$(find "$ROOT_DIR/services/order-service/build/libs" -maxdepth 1 -name 'order-service.jar' | head -1)"
env SERVER_PORT=18191 \
  DB_URL=jdbc:postgresql://127.0.0.1:15434/orders DB_USERNAME=ecom DB_PASSWORD=ecom \
  OAUTH_ISSUER_URI=http://127.0.0.1:18185/realms/client-authz OAUTH_AUDIENCE=order-service \
  CHECKOUT_SAGA_ENABLED=false OUTBOX_INITIAL_DELAY_MS=3600000 \
  KAFKA_BOOTSTRAP_SERVERS=127.0.0.1:1 \
  java -jar "$JAR" >"$WORK/order.log" 2>&1 &
ORDER_PID=$!
wait_http "order-service" "http://127.0.0.1:18191/health/live" 180

python3 "$ROOT_DIR/scripts/verify_client_credentials.py" \
  "http://127.0.0.1:18185" "http://127.0.0.1:18191" ecom-ccauth-postgres
