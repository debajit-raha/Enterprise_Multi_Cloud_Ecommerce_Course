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
