#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONTRACTS_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
COMPOSE_FILE="$CONTRACTS_DIR/compose.yaml"

cleanup() {
  docker compose -f "$COMPOSE_FILE" down -v --remove-orphans >/dev/null 2>&1 || true
}
trap cleanup EXIT

docker compose -f "$COMPOSE_FILE" up -d
python3 "$CONTRACTS_DIR/scripts/verify_schema_registry.py"
docker compose -f "$COMPOSE_FILE" exec -T kafka \
  /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --list | grep -qx '_schemas'
echo "OK: real Kafka broker contains _schemas topic and Schema Registry compatibility checks passed"
