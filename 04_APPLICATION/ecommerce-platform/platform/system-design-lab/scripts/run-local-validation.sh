#!/usr/bin/env bash
# Offline/local-only validation for the reference 60 system-design lab.
# Starts real 127.0.0.1 loopback backend/gateway HTTP servers for bounded
# rate-limit, timeout/retry, circuit-breaker, bulkhead and graceful-drain
# scenarios, runs a deterministic autoscaling policy simulation, performs
# static Terraform/source review and assumption-based capacity arithmetic.
# It never calls AWS, WAF, API Gateway, ECS, RDS, DynamoDB, Kafka or any
# external host and never runs Terraform plan/apply/destroy.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$PACKAGE_DIR/../../../.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/system-design-60-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python sources, checking shell syntax, parsing JSON configs and checking Terraform formatting..."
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
for json_path in sorted((package / "config").glob("*.json")) + sorted((package / "fixtures").glob("*.json")):
    json.loads(json_path.read_text(encoding="utf-8"))
print(f"Python syntax compiled without bytecode writes for {len(files)} files; JSON configs/fixtures parsed.")
PY
bash -n "$PACKAGE_DIR/scripts/run-local-validation.sh"
terraform -chdir="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform" fmt -check -recursive

echo "[2/8] Scanning package for secrets, DB/state residue, markers and suppressions..."
python3 "$PACKAGE_DIR/scripts/scan_project.py"

echo "[3/8] Running offline unit and real-loopback integration tests..."
cd "$PACKAGE_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Executing real 127.0.0.1 loopback resilience scenarios and deterministic autoscaling simulation..."
python3 "$PACKAGE_DIR/scripts/run_local_lab.py" --output "$TMP_ROOT/local-lab-evidence.json"
python3 - "$TMP_ROOT/local-lab-evidence.json" <<'PY'
from pathlib import Path
import json
import sys

evidence = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert evidence["reference"] == "60"
assert evidence["local_only"] is True
assert evidence["bind_host"] == "127.0.0.1"
assert evidence["cloud_actions"] == "NOT EXECUTED"
assert evidence["aws_autoscaling_executed"] == "NOT EXECUTED"
assert evidence["kafka_broker_executed"] == "NOT EXECUTED"
assert evidence["overall_passed"] is True
assert evidence["scenario_count"] == 8
assert evidence["scenarios_passed"] == 8
by_name = {item["scenario"]: item for item in evidence["scenarios"]}
for name, item in by_name.items():
    assert item["passed"] is True, name
    assert item["checks"], name
burst = by_name["rate_limit_burst"]["details"]
assert burst["allowed_status_200"] == 10, burst
assert burst["rejected_status_429"] == 30, burst
assert burst["sample_429_body"] == {"error": "rate_limited", "message": "Too many requests"}, burst
assert burst["retry_after_values"] == ["1"], burst
retry = by_name["timeout_retry_recovery"]["details"]
assert retry["status"] == 200 and retry["gateway_attempts"] == 3, retry
timeout = by_name["downstream_timeout_bounded"]["details"]
assert timeout["status"] == 503 and timeout["attempts"] == 3, timeout
assert timeout["error"] == "upstream_timeout", timeout
assert timeout["elapsed_ms"] < timeout["max_elapsed_ms"], timeout
circuit = by_name["circuit_open_and_recovery"]["details"]
assert circuit["first_status"] == 503 and circuit["first_error"] == "upstream_failed", circuit
assert circuit["open_rejection_statuses"] == [503, 503], circuit
assert set(circuit["open_rejection_errors"]) == {"circuit_open"}, circuit
assert circuit["open_rejection_attempts"] == [0, 0], circuit
assert circuit["recovery_status"] == 200 and circuit["recovery_attempts"] == 1, circuit
bulkhead = by_name["bulkhead_saturation"]["details"]
assert bulkhead["success_status_200"] == 4, bulkhead
assert bulkhead["rejected_bulkhead_503"] == 4, bulkhead
drain = by_name["graceful_drain"]["details"]
assert drain["readiness_during_drain_status"] == 503, drain
assert drain["liveness_during_drain_status"] == 200, drain
assert drain["new_work_during_drain_status"] == 503, drain
assert drain["inflight_status"] == 200, drain
assert drain["drain_elapsed_ms"] < drain["max_wait_ms"], drain
sim = by_name["autoscaling_policy_simulation"]["details"]
assert sim["simulation_only"] is True and sim["final_desired"] == 1, sim
assert sim["within_bounds"] is True, sim
assert sim["blocked_scale_in_in_flight"] >= 1 and sim["scale_in_cooldown_blocks"] >= 1, sim
print("Measured local lab scenarios passed:")
print(
    f"  baseline: statuses={by_name['baseline']['details']['statuses']}"
)
print(
    f"  rate_limit_burst: 200={burst['allowed_status_200']} 429={burst['rejected_status_429']} "
    f"retry_after={burst['retry_after_values']} body={burst['sample_429_body']}"
)
print(
    f"  timeout_retry_recovery: status={retry['status']} attempts={retry['gateway_attempts']} "
    f"elapsed_ms={retry['elapsed_ms']}"
)
print(
    f"  downstream_timeout_bounded: status={timeout['status']} error={timeout['error']} "
    f"attempts={timeout['attempts']} elapsed_ms={timeout['elapsed_ms']}"
)
print(
    f"  circuit_open_and_recovery: first={circuit['first_status']}/{circuit['first_error']} "
    f"open_rejections={circuit['open_rejection_attempts']} recovery={circuit['recovery_status']}"
)
print(
    f"  bulkhead_saturation: 200={bulkhead['success_status_200']} "
    f"503_bulkhead={bulkhead['rejected_bulkhead_503']} elapsed_ms={bulkhead['elapsed_ms']}"
)
print(
    f"  graceful_drain: ready={drain['readiness_during_drain_status']} "
    f"live={drain['liveness_during_drain_status']} new_work={drain['new_work_during_drain_status']} "
    f"inflight={drain['inflight_status']} elapsed_ms={drain['drain_elapsed_ms']}"
)
print(
    f"  autoscaling_policy_simulation: out={sim['scale_out_events']} in={sim['scale_in_events']} "
    f"blocked_inflight={sim['blocked_scale_in_in_flight']} cooldown_blocks={sim['scale_in_cooldown_blocks']} "
    f"final={sim['final_desired']} simulation_only={sim['simulation_only']}"
)
PY

echo "[5/8] Running offline Terraform topology/security-group/service-source and config checklist review..."
python3 "$PACKAGE_DIR/scripts/validate_topology_and_resilience.py" --output "$TMP_ROOT/topology-review.json"
python3 - "$TMP_ROOT/topology-review.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["reference"] == "60"
assert report["local_only"] is True
assert report["cloud_actions"] == "NOT EXECUTED"
assert report["terraform_plan_apply_destroy_executed"] == "NOT EXECUTED"
assert report["passed"] is True, report["errors"]
assert report["checks_total"] == report["checks_passed"] == 42, report["checks_total"]
gap_ids = {gap["id"] for gap in report["recorded_gaps"]}
expected_gaps = {
    "GAP-CIDR",
    "GAP-RETRY-JITTER",
    "GAP-BULKHEAD",
    "GAP-CIRCUIT-HALFOPEN",
    "GAP-RDS-POOL",
    "GAP-RDS-HA",
}
assert gap_ids == expected_gaps, gap_ids
source = report["source_review"]
flags = source["source_flags"]
assert flags["idempotency_key_present"] is True
assert flags["request_timeout_present"] is True
assert flags["connect_timeout_present"] is True
assert flags["retryable_statuses_include_429_and_5xx"] is True
assert flags["circuit_breaker_present"] is True
assert flags["readiness_checks_database"] is True
assert flags["jitter_present"] is False
assert flags["bulkhead_present"] is False
assert flags["application_rate_limit_present"] is False
assert flags["circuit_half_open_state_present"] is False
print(
    f"Static topology review passed: {report['checks_passed']}/{report['checks_total']} checks; "
    f"{len(report['recorded_gaps'])} honest gaps recorded; cloud_actions={report['cloud_actions']}"
)
for gap in report["recorded_gaps"]:
    print(f"  {gap['id']} [{gap['status']}]: {gap['finding']}")
PY

echo "[6/8] Computing assumption-based RDS pool, DynamoDB capacity/GSI/hot-partition and Kafka lag review..."
python3 "$PACKAGE_DIR/scripts/analyze_capacity.py" --output "$TMP_ROOT/capacity-review.json"
python3 - "$TMP_ROOT/capacity-review.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["reference"] == "60"
assert report["assumption_based_only"] is True
assert report["cloud_actions"] == "NOT EXECUTED"
assert report["aws_rds_measured"] == "NOT EXECUTED"
assert report["aws_dynamodb_measured"] == "NOT EXECUTED"
assert report["kafka_broker_executed"] == "NOT EXECUTED"
assert "NOT A CLOUD BENCHMARK" in report["status"]
rds = report["rds_review"]
assert rds["per_service_max_pool"] == 9, rds
assert rds["configured_hikari_max_pool"] == 10, rds
assert rds["configured_within_budget"] is False, rds
dynamo = report["dynamodb_review"]
assert dynamo["provisioned_rcu"] == 358, dynamo
assert dynamo["provisioned_wcu"] == 2286, dynamo
assert dynamo["hot_partition_risk"] is True, dynamo
assert dynamo["gsi_write_amplification_factor"] == 2.0, dynamo
kafka = report["kafka_review"]
assert kafka["effective_consumers"] == 6, kafka
assert kafka["requested_consumer_slots"] == 6, kafka
assert kafka["batches_to_drain_target_lag"] == 20, kafka
assert kafka["optimistic_drain_seconds"] == 40.0, kafka
assert report["passed_as_planning_review"] is True
print(
    "Assumption-based capacity review passed (NOT a cloud benchmark): "
    f"RDS per_service_max_pool={rds['per_service_max_pool']} configured_hikari={rds['configured_hikari_max_pool']} "
    f"within_budget={rds['configured_within_budget']}; "
    f"DynamoDB provisioned_rcu={dynamo['provisioned_rcu']} provisioned_wcu={dynamo['provisioned_wcu']} "
    f"hot_partition_risk={dynamo['hot_partition_risk']}; "
    f"Kafka effective_consumers={kafka['effective_consumers']}/{kafka['requested_consumer_slots']} "
    f"batches_to_drain={kafka['batches_to_drain_target_lag']} "
    f"optimistic_drain_seconds={kafka['optimistic_drain_seconds']}"
)
PY

echo "[7/8] Running existing secret-scan and Terraform structure compatibility gates..."
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$PACKAGE_DIR"
python3 "$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py"

echo "[8/8] Validating reference 60 exact file sections, diagrams, evidence/docs and service map..."
python3 "$PACKAGE_DIR/scripts/verify_reference_60.py"

echo "LOCAL VALIDATION PASSED: real 127.0.0.1 loopback rate-limit/timeout-retry/circuit/bulkhead/drain scenarios, deterministic autoscaling simulation, static Terraform/source review, assumption-based capacity arithmetic, scanner/secret gates and reference 60 documentation/map validation succeeded with NO AWS/Azure/GCP cloud calls."
