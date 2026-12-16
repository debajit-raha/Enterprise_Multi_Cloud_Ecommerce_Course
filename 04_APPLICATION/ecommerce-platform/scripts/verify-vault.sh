#!/usr/bin/env bash
set -euo pipefail

# Reference 43: real local HashiCorp Vault 2.2.2 dev server + PostgreSQL 18.7 lab.
# Tests KV v2 + versioning, policies, dynamic DB credentials, lease revocation,
# token revocation, and real order-service secret injection (DB URL from KV +
# dynamic database username/password with no DB_* env vars). No secret values
# are printed; the Vault container uses --log-driver none so dev root token is
# not persisted in Docker logs. Dev mode/in-memory is local teaching only.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK_DIR="$(mktemp -d)"
ORDER_PID=""
ORDER_PORT=18192
NETWORK=ecom-vault-lab-net
PG=ecom-vault-postgres
VAULT=ecom-vault-server

VAULT_IMAGE="hashicorp/vault@sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6"
POSTGRES_IMAGE="postgres:18.7"

cleanup() {
  set +e
  if [[ -n "${ORDER_PID}" ]]; then
    kill "$ORDER_PID" 2>/dev/null
    sleep 1
    kill -9 "$ORDER_PID" 2>/dev/null
  fi
  if [[ "${VAULT_DEBUG:-0}" == "1" && -f "$WORK_DIR/order.log" ]]; then
    tail -80 "$WORK_DIR/order.log" >&2
  fi
  docker rm -f "$ORDER_PID" >/dev/null 2>&1
  docker rm -f "$VAULT" "$PG" >/dev/null 2>&1
  docker network rm "$NETWORK" >/dev/null 2>&1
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

if [[ "${VAULT_SKIP_BUILD:-0}" != "1" ]]; then
  (cd "$ROOT_DIR/services/order-service" && ./gradlew --no-daemon --console=plain bootJar >/dev/null)
fi

docker rm -f "$VAULT" "$PG" >/dev/null 2>&1 || true
docker network rm "$NETWORK" >/dev/null 2>&1 || true
docker network create "$NETWORK" >/dev/null

docker run -d --name "$PG" --network "$NETWORK" --network-alias postgres \
  -p 127.0.0.1:15435:5432 \
  -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom "$POSTGRES_IMAGE" >/dev/null
for ((i=1; i<=120; i++)); do
  if docker exec "$PG" pg_isready -U ecom >/dev/null 2>&1; then break; fi
  sleep 1
done

# Seed two databases and two group roles: readonly lab role and orders app owner role.
for ((i=1; i<=30; i++)); do
  if docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d ecom -v ON_ERROR_STOP=1 -c "CREATE DATABASE vault_lab" >/dev/null 2>&1; then break; fi
  sleep 1
done
docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d ecom -v ON_ERROR_STOP=1 -c "CREATE DATABASE orders" >/dev/null
docker exec -i -e PGPASSWORD=ecom "$PG" psql -U ecom -d ecom -v ON_ERROR_STOP=1 <<'SQL' >/dev/null
CREATE ROLE ecom_readonly NOLOGIN;
CREATE ROLE ecom_orders_owner NOLOGIN;
GRANT CONNECT ON DATABASE vault_lab TO ecom_readonly;
GRANT USAGE ON SCHEMA public TO ecom_readonly;
GRANT ALL ON DATABASE orders TO ecom_orders_owner;
GRANT ALL ON SCHEMA public TO ecom_orders_owner;
SQL
docker exec -i -e PGPASSWORD=ecom "$PG" psql -U ecom -d vault_lab -v ON_ERROR_STOP=1 <<'SQL' >/dev/null
CREATE TABLE lab_items (id INT PRIMARY KEY, name TEXT NOT NULL);
INSERT INTO lab_items VALUES (1, 'vault-dynamic-secret-readable');
GRANT SELECT ON lab_items TO ecom_readonly;
SQL
docker exec -i -e PGPASSWORD=ecom "$PG" psql -U ecom -d orders -v ON_ERROR_STOP=1 <<'SQL' >/dev/null
ALTER SCHEMA public OWNER TO ecom_orders_owner;
SQL

# Generate ephemeral dev root token at runtime; never echo or write to repo.
ROOT_TOKEN="$(openssl rand -hex 24)"
docker run -d --name "$VAULT" --network "$NETWORK" --log-driver none \
  -p 127.0.0.1:18200:8200 \
  -e VAULT_DEV_ROOT_TOKEN_ID="$ROOT_TOKEN" \
  -e VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200 \
  "$VAULT_IMAGE" server -dev >/dev/null
wait_http "Vault dev server" "http://127.0.0.1:18200/v1/sys/health" 90

JAR="$(find "$ROOT_DIR/services/order-service/build/libs" -maxdepth 1 -name 'order-service.jar' | head -1)"
[[ -n "$JAR" ]] || { echo "Missing order-service.jar" >&2; exit 1; }

VAULT_ROOT_TOKEN="$ROOT_TOKEN" VAULT_ADDR="http://127.0.0.1:18200" \
  VAULT_PG_CONTAINER="$PG" VAULT_ORDER_JAR="$JAR" VAULT_ORDER_PORT="$ORDER_PORT" \
  VAULT_WORK_DIR="$WORK_DIR" VAULT_ROOT_DIR="$ROOT_DIR" \
  python3 "$ROOT_DIR/scripts/verify_vault.py"

python3 "$ROOT_DIR/scripts/verify_secrets_scan.py" --root "$ROOT_DIR"
echo "OK: reference 43 local Vault + PostgreSQL lab and secret-scan gate passed"
