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
