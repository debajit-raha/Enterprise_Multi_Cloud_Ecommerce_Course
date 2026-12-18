#!/usr/bin/env bash
# Offline/local-only validation for reference 56 release/deployment report gate.
# Executes gate tests, workflow audit, synthetic test-fixture PASS path, honest
# local-readiness FAILED/blocked path, scanners and doc validator. Never calls
# AWS/Azure/GCP, never deploys, rolls back or modifies cloud resources.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_ROOT="$(cd "$PACKAGE_DIR/../.." && pwd)"
WORKSPACE_ROOT="$(cd "$PACKAGE_DIR/../../../.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/rgate56-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python sources, checking shell syntax and parsing config/fixtures..."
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
for json_path in sorted(package.rglob("*.json")):
    json.loads(json_path.read_text(encoding="utf-8"))
print(f"Python syntax compiled without bytecode writes for {len(files)} files; JSON config/fixtures parsed.")
PY
bash -n "$PACKAGE_DIR/scripts/run-local-validation.sh"
python3 - "$APP_ROOT/.github/workflows" <<'PY'
from pathlib import Path
import sys
import yaml
root = Path(sys.argv[1])
files = sorted(path for path in root.iterdir() if path.suffix in {".yml", ".yaml"})
assert files, "no workflow files found"
for path in files:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"workflow root must be mapping: {path}"
print(f"Parsed {len(files)} workflow YAML files.")
PY

echo "[2/8] Scanning release-gate package and workflows for secrets/state/markers/suppressions..."
python3 "$PACKAGE_DIR/scripts/scan_project.py"

echo "[3/8] Running offline release-gate, workflow-audit, fake-aws deploy/rollback and loopback smoke tests..."
cd "$PACKAGE_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Auditing GitHub Actions workflows (pinned SHAs, OIDC, manual environment, rollback/post-deploy)..."
python3 "$PACKAGE_DIR/scripts/validate_workflows.py" --output "$TMP_ROOT/workflow-audit.json" > /dev/null
python3 - "$TMP_ROOT/workflow-audit.json" <<'PY'
from pathlib import Path
import json, sys
audit = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert audit["passed"] is True, audit["errors"]
assert audit["manual_environment_approval_required"] is True
assert audit["cloud_actions"] == "NOT EXECUTED"
assert {item["file"] for item in audit["workflows"]} == {"ci.yml", "release-deploy.yml"}
print("Workflow audit passed: ci.yml + release-deploy.yml pinned/OIDC/manual-environment/rollback valid; cloud_actions=NOT EXECUTED.")
PY

echo "[5/8] Checking synthetic gate-contract PASS path in explicit test-fixture mode..."
python3 "$PACKAGE_DIR/scripts/generate_deployment_report.py" \
  --bundle "$PACKAGE_DIR/fixtures/complete_pass_bundle.json" \
  --stage final --allow-test-fixture \
  --output-json "$TMP_ROOT/pass-report.json" \
  --output-markdown "$TMP_ROOT/pass-report.md" > "$TMP_ROOT/pass-summary.json"
python3 - "$TMP_ROOT/pass-report.json" "$TMP_ROOT/pass-report.md" <<'PY'
from pathlib import Path
import json, sys
report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
markdown = Path(sys.argv[2]).read_text(encoding="utf-8")
assert report["gate_result"] == "PASS" and report["deployment_blocked"] is False
assert report["test_fixture_mode"] is True
assert report["human_approval_required"] is True
assert report["release_approval"] == "NOT_APPROVED_BY_GATE"
assert report["cloud_actions"] == "NOT EXECUTED"
assert len(report["categories"]) == 19
assert all(item["status"] == "PASS" for item in report["categories"])
assert report["workflow_audit"]["passed"] is True
assert "Deployment Report — Reference 56 — PASS" in markdown
assert "never approves/releases" in markdown
print("Synthetic gate-contract PASS path passed under explicit test-fixture mode (not release evidence; human approval required).")
PY

echo "[6/8] Checking honest local-readiness bundle returns FAILED and blocks deployment..."
set +e
python3 "$PACKAGE_DIR/scripts/generate_deployment_report.py" \
  --bundle "$PACKAGE_DIR/fixtures/local_readiness_bundle.json" \
  --stage final \
  --output-json "$TMP_ROOT/blocked-report.json" \
  --output-markdown "$TMP_ROOT/blocked-report.md" > "$TMP_ROOT/blocked-summary.json"
BLOCKED_EXIT=$?
set -e
if [[ "$BLOCKED_EXIT" -eq 0 ]]; then
  echo "local readiness bundle unexpectedly passed the release gate" >&2
  exit 1
fi
python3 - "$TMP_ROOT/blocked-report.json" <<'PY'
from pathlib import Path
import json, sys
report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["gate_result"] == "FAILED" and report["deployment_blocked"] is True
assert report["human_approval_required"] is True
assert report["release_approval"] == "NOT_APPROVED_BY_GATE"
statuses = {item["category"]: item["status"] for item in report["categories"]}
assert len(statuses) == 19 and set(statuses.values()) == {"NOT_EXECUTED"}
assert len(report["blocking_reasons"]) >= 19
print("Local readiness bundle correctly returned FAILED and blocked deployment (19 mandatory categories NOT_EXECUTED).")
PY

echo "[7/8] Running existing secret-scan compatibility gate on package and workflows..."
python3 "$APP_ROOT/scripts/verify_secrets_scan.py" --root "$PACKAGE_DIR"
python3 "$APP_ROOT/scripts/verify_secrets_scan.py" --root "$APP_ROOT/.github/workflows"

echo "[8/8] Validating reference 56 exact file sections, diagrams, policy/workflow/docs and map..."
python3 "$PACKAGE_DIR/scripts/verify_reference_56.py"

echo "LOCAL VALIDATION PASSED: release gate PASS/FAILED logic, pinned/OIDC/manual-environment workflow audit, fake-aws immutable-digest deploy/rollback helper, loopback smoke probe, scanners and reference 56 doc/map validation succeeded with NO AWS/Azure/GCP cloud calls."
