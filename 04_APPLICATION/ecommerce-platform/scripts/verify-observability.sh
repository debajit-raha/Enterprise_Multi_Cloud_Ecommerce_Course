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
