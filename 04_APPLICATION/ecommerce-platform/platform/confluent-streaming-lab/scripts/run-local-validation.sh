#!/usr/bin/env bash
# Offline/local-only validation for the reference 61 Confluent/Kafka streaming lab.
# Runs only in-process deterministic simulations plus static contract/source
# review and existing offline secret/Terraform structure gates. It never starts
# Docker, Kafka 4.4.0, Schema Registry 8.4.1, Confluent Cloud, AWS or any
# broker/cloud CLI, and never runs Terraform plan/apply/destroy.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$PACKAGE_DIR/../../../.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/streaming-61-validation.XXXXXX")"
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
json_paths = sorted((package / "config").glob("*.json")) + sorted((package / "fixtures").glob("*.json"))
for json_path in json_paths:
    json.loads(json_path.read_text(encoding="utf-8"))
print(
    f"Python syntax compiled without bytecode writes for {len(files)} files; "
    f"{len(json_paths)} JSON configs/fixtures parsed."
)
PY
bash -n "$PACKAGE_DIR/scripts/run-local-validation.sh"
terraform -chdir="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform" fmt -check -recursive

echo "[2/8] Scanning package for secrets, DB/state residue, markers and suppressions..."
python3 "$PACKAGE_DIR/scripts/scan_project.py"

echo "[3/8] Running offline unit and streaming-semantics tests..."
cd "$PACKAGE_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Running deterministic in-process streaming lab scenarios..."
python3 "$PACKAGE_DIR/scripts/run_local_lab.py" --output "$TMP_ROOT/local-lab-evidence.json"
python3 - "$TMP_ROOT/local-lab-evidence.json" <<'PY'
from pathlib import Path
import json
import sys

evidence = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert evidence["reference"] == "61"
assert evidence["local_only"] is True
assert evidence["cloud_actions"] == "NOT EXECUTED"
assert evidence["kafka_broker_executed"] == "NOT EXECUTED"
assert evidence["schema_registry_executed"] == "NOT EXECUTED"
assert evidence["confluent_cloud_executed"] == "NOT EXECUTED"
assert evidence["docker_executed"] == "NOT EXECUTED"
assert evidence["overall_passed"] is True
assert evidence["scenario_count"] == 10
assert evidence["scenarios_passed"] == 10
assert evidence["checks_total"] == 108, evidence["checks_total"]
assert evidence["checks_passed"] == 108, evidence["checks_passed"]
by_name = {item["scenario"]: item for item in evidence["scenarios"]}
for name, item in by_name.items():
    assert item["passed"] is True, name
    assert item["checks"], name
catalog = by_name["catalog_integrity"]["details"]
assert catalog["event_topics"] == 8 and catalog["dlq_topics"] == 3
assert catalog["subjects"] == 21 and catalog["sample_events"] == 21
samples = by_name["sample_event_validation"]["details"]
assert samples["validated"] == 21 and samples["schema_failures"] == 0
assert samples["pii_document_keys"] == 0
evolution = by_name["schema_evolution"]["details"]
assert evolution["compatible"] == 3 and evolution["breaking"] == 5
partitions = by_name["partition_ordering"]["details"]
assert partitions["partitions"] == 12 and partitions["records"] == 15
assert partitions["same_key_same_partition"] is True
assert partitions["per_key_order_preserved"] is True
assert partitions["offsets_contiguous"] is True
rebalance = by_name["consumer_rebalance"]["details"]
assert rebalance["records"] == 48 and rebalance["lag_after_rebalance"] == 0
assert rebalance["expected_sizes"] == {"2": 6, "3": 4, "4": 3}
offset = by_name["offset_lag_replay"]["details"]
assert offset["produced"] == 600 and offset["attempts"] == 200
assert offset["committed_after_eight_cycles"] == 197
assert offset["lag_after_eight_cycles"] == 403
assert offset["ingested"] == 195 and offset["duplicates_ignored"] == 3
assert offset["poison_dead_lettered"] == 2
assert offset["replay_lag"] == 0 and offset["replay_total_unique"] == 600
outbox = by_name["outbox_relay_retry"]["details"]
assert outbox["rows_total"] == 12 and outbox["published_rows"] == 11
assert outbox["dead_letter_row_ids"] == [6]
assert outbox["duplicate_events"] == 2
assert outbox["duplicate_event_ids"] == ["evt-row-04", "evt-row-05"]
assert outbox["broker_records"] == 13 and outbox["total_attempts"] == 29
compaction = by_name["compaction_tombstone"]["details"]
assert compaction["raw_records"] == 19 and compaction["compacted_records"] == 5
assert compaction["tombstone_keys"] == ["key-0"]
assert compaction["synthetic_topic_cataloged"] is False
dlq = by_name["dlq_replay"]["details"]
assert dlq["cycle1_committed"] == 6 and dlq["cycle1_lag"] == 2
assert dlq["cycle1_dlq"] == 2 and dlq["seek_offset"] == 6
assert dlq["cycle2_lag"] == 0 and dlq["replay_appended"] == 1
assert dlq["remaining_dlq"] == 1 and dlq["final_ingested"] == 7
cli = by_name["cli_plan"]["details"]
assert cli["executed"] is False and cli["localBrokerExecuted"] is False
assert cli["cloud_actions"] == "NOT EXECUTED"
assert cli["counts"]["topicsCreated"] == 11
assert cli["counts"]["subjectsRegistered"] == 21
assert cli["counts"]["consumerGroupsDescribed"] == 3
assert cli["counts"]["aclTemplates"] == 2
print("In-process streaming scenarios passed:")
print(
    "  catalog/sample/schema: "
    f"topics=11 (8 event + 3 DLQ), subjects=21, events=21 validated, "
    f"evolution compatible={evolution['compatible']} breaking={evolution['breaking']}"
)
print(
    "  partition_ordering: "
    f"topic={partitions['topic']} partitions={partitions['partitions']} "
    f"records={partitions['records']} partitions_by_key={partitions['partitions_by_key']}"
)
print(
    "  consumer_rebalance: "
    f"records={rebalance['records']} sizes={rebalance['expected_sizes']} "
    f"lag_after_rebalance={rebalance['lag_after_rebalance']}"
)
print(
    "  offset_lag_replay: "
    f"produced={offset['produced']} attempts={offset['attempts']} "
    f"committed={offset['committed_after_eight_cycles']} lag={offset['lag_after_eight_cycles']} "
    f"ingested={offset['ingested']} duplicates_ignored={offset['duplicates_ignored']} "
    f"poison_dlq={offset['poison_dead_lettered']} replay_lag={offset['replay_lag']}"
)
print(
    "  outbox_relay_retry: "
    f"rows={outbox['rows_total']} published={outbox['published_rows']} "
    f"duplicates={outbox['duplicate_events']} {outbox['duplicate_event_ids']} "
    f"broker_records={outbox['broker_records']} dead_letter={outbox['dead_letter_row_ids']}"
)
print(
    "  compaction_tombstone: "
    f"raw={compaction['raw_records']} compacted={compaction['compacted_records']} "
    f"tombstones={compaction['tombstone_keys']} "
    f"catalog_event_topics_use_delete={compaction['catalog_event_topics_use_delete']}"
)
print(
    "  dlq_replay: "
    f"cycle1 committed={dlq['cycle1_committed']} lag={dlq['cycle1_lag']} "
    f"dlq={dlq['cycle1_dlq']} seek={dlq['seek_offset']} cycle2 lag={dlq['cycle2_lag']} "
    f"replayed={dlq['replay_appended']} remaining_dlq={dlq['remaining_dlq']}"
)
PY

echo "[5/8] Running static repository streaming contract and service-source audit..."
python3 "$PACKAGE_DIR/scripts/validate_streaming_contracts.py" --output "$TMP_ROOT/contract-audit.json"
python3 - "$TMP_ROOT/contract-audit.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["reference"] == "61"
assert report["local_only"] is True
assert report["cloud_actions"] == "NOT EXECUTED"
assert report["kafka_broker_executed"] == "NOT EXECUTED"
assert report["schema_registry_executed"] == "NOT EXECUTED"
assert report["confluent_cloud_executed"] == "NOT EXECUTED"
assert report["docker_executed"] == "NOT EXECUTED"
assert report["terraform_plan_apply_destroy_executed"] == "NOT EXECUTED"
assert report["passed"] is True, [c for c in report["audit_checks"] if not c["passed"]]
assert report["catalog_checks_total"] == 20
assert report["catalog_checks_passed"] == 20
assert report["audit_checks_total"] == 52
assert report["audit_checks_passed"] == 52
assert report["checks_total"] == 72
assert report["checks_passed"] == 72
assert report["sample_events"]["events"] == 21
assert report["sample_events"]["validated"] == 21
assert report["sample_events"]["errors"] == []
assert report["sample_events"]["pii_hits"] == []
checklist = report["checklist"]
assert checklist["areas"] == 10 and checklist["items"] == 16
assert checklist["all_cloud_evidence_not_executed"] is True
assert checklist["ids"][0] == "S61-01" and checklist["ids"][-1] == "S61-16"
gap_ids = {gap["id"] for gap in report["recorded_gaps"]}
expected_gaps = {
    "GAP-TOPIC-IAC",
    "GAP-ACL-IAC",
    "GAP-REPLICATION",
    "GAP-AUTO-CREATE",
    "GAP-RETENTION",
    "GAP-ANALYTICS-DLQ",
    "GAP-DLQ-SCHEMA",
    "GAP-DLQ-NAMING",
    "GAP-EXACTLY-ONCE",
    "GAP-COMPOSE-HEALTHCHECK",
}
assert gap_ids == expected_gaps, gap_ids
print(
    f"Static streaming contract audit passed: {report['checks_passed']}/{report['checks_total']} checks "
    f"(catalog {report['catalog_checks_passed']}/20, audit {report['audit_checks_passed']}/52); "
    f"{len(report['recorded_gaps'])} honest gaps recorded; cloud_actions={report['cloud_actions']}"
)
for gap in report["recorded_gaps"]:
    print(f"  {gap['id']} [{gap['status']}]: {gap['finding']}")
PY

echo "[6/8] Evaluating qualitative streaming platform comparison..."
python3 "$PACKAGE_DIR/scripts/compare_platforms.py" --output "$TMP_ROOT/comparison.json"
python3 - "$TMP_ROOT/comparison.json" <<'PY'
from pathlib import Path
import json
import sys

result = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert result["scope"] == "qualitative-teaching-comparison"
assert result["cloud_actions"] == "NOT EXECUTED"
assert result["benchmark_claim"] is False
assert result["price_claim"] is False
assert result["passed"] is True, result["errors"]
assert result["platform_count"] == 9
assert abs(sum(result["weights"].values()) - 1.0) < 1e-9
assert len(result["non_equivalence_warnings"]) >= 5
assert result["kafka_api_compatible_platforms"] == [
    "confluent-cloud",
    "amazon-msk",
    "apache-kafka",
    "azure-event-hubs",
], result["kafka_api_compatible_platforms"]
assert result["ranked"][0]["id"] == "confluent-cloud"
assert result["ranked"][-1]["id"] == "aws-sqs-sns"
print(
    f"Qualitative comparison passed: {result['platform_count']} platforms, "
    f"{len(result['non_equivalence_warnings'])} non-equivalence warnings, "
    "no benchmark/price claim; cloud_actions=NOT EXECUTED"
)
for item in result["ranked"]:
    print(
        f"  {item['rank']}. {item['name']}: weighted_score={item['weighted_score']} "
        f"kafka_api_compatible={item['kafkaApiCompatible']}"
    )
PY

echo "[7/8] Running existing offline contract, secret-scan and Terraform structure gates..."
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$PACKAGE_DIR"
python3 "$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py"

echo "[8/8] Validating reference 61 exact file sections, diagrams, evidence/docs and service map..."
python3 "$PACKAGE_DIR/scripts/verify_reference_61.py"

echo "LOCAL VALIDATION PASSED: deterministic in-process streaming/schema/partition/consumer/outbox/DLQ/compaction simulations, static repository streaming contract/service audit, qualitative platform comparison, existing offline contract/secret/Terraform gates and reference 61 documentation/map validation succeeded. This runner executes no Docker/broker/registry/Confluent CLI/Console or cloud action; a separate operator local loopback Kafka 4.4.0/Schema Registry 8.4.1 Docker drill was executed and torn down 2026-12-20 as documented in README/doc 61; all cloud/Confluent CLI/Console actions remain NOT EXECUTED."
