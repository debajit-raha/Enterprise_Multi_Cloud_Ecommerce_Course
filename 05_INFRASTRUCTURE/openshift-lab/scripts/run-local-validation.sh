#!/usr/bin/env bash
# Offline/local-only validation for reference 57 OpenShift decision + isolated lab.
# Real offline kustomize render + policy validator + loopback probe smoke only.
# Never runs oc/kubectl apply, starts a cluster, uses Docker/cloud credentials or calls cloud APIs.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$LAB_DIR/../.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/oslab57-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python, checking shell syntax and rendering OpenShift manifests offline with kubectl kustomize..."
python3 - "$LAB_DIR" <<'PY'
from pathlib import Path
import sys
import yaml

lab = Path(sys.argv[1])
files = sorted(path for path in lab.rglob("*.py") if "__pycache__" not in path.parts)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
yaml_files = sorted(lab.glob("*.yaml"))
if not yaml_files:
    raise SystemExit("no manifest YAML files found")
for path in yaml_files:
    docs = [doc for doc in yaml.safe_load_all(path.read_text(encoding="utf-8")) if doc is not None]
    assert docs and all(isinstance(doc, dict) for doc in docs), path
print(f"Python syntax compiled for {len(files)} files; parsed {len(yaml_files)} manifest files.")
PY
bash -n "$LAB_DIR/scripts/run-local-validation.sh"

echo "[2/8] Scanning lab manifests/scripts, tests, README and ADR-0022 for secrets/state/markers/suppressions..."
python3 "$LAB_DIR/scripts/scan_project.py"

echo "[3/8] Running offline manifest/policy/ADR/probe loopback tests..."
cd "$LAB_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Rendering with real kubectl kustomize and validating isolation/security/RBAC/NetworkPolicy/Route/HPA/PDB + probe..."
python3 "$LAB_DIR/scripts/validate_lab.py" --probe-smoke --output "$TMP_ROOT/lab-report.json" > "$TMP_ROOT/lab-out.json"
python3 - "$TMP_ROOT/lab-report.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["passed"] is True, report["errors"]
assert report["reference"] == "57" and report["lab_only"] is True
assert report["namespace"] == "ecom-openshift-lab"
assert report["resource_count"] == 17
assert report["cloud_actions"] == "NOT EXECUTED"
assert report["cluster_actions"] == "NOT EXECUTED"
assert report["checks_passed"] >= 60
assert report["probe_smoke"]["passed"] is True
assert len(report["errors"]) == 0
print(
    f"OpenShift lab validator passed: {report['resource_count']} rendered resources, "
    f"{report['checks_passed']} policy checks, probe loopback smoke passed; cloud/cluster actions NOT EXECUTED."
)
PY

echo "[5/8] Checking ADR-0022 decision boundary and teardown/residual guidance..."
python3 - "$WORKSPACE_ROOT" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1])
adr = (root / "02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md").read_text(encoding="utf-8")
readme = (root / "05_INFRASTRUCTURE/openshift-lab/README.md").read_text(encoding="utf-8")
normalized = " ".join(adr.split())
for token in (
    "Status: **PROPOSED",
    "ECS Fargate remains the primary AWS runtime",
    "optional, isolated, comparison/teaching-lab only",
    "does not approve OpenShift as a primary or additional production runtime",
    "new ADR with explicit",
    "NOT EXECUTED",
    "zero cost is never claimed",
):
    assert token in normalized, f"ADR missing decision boundary: {token}"
for token in (
    "zero cost is never claimed",
    "residual",
    "teardown",
    "time-box",
    "NOT EXECUTED",
    "kubectl kustomize",
    "NetworkPolicy",
    "Route",
    "HPA",
):
    assert token in readme, f"README missing lab/teardown guidance: {token}"
print("ADR decision boundary and README apply/teardown/residual guidance checked.")
PY

echo "[6/8] Re-rendering to confirm deterministic kustomize output..."
kubectl kustomize "$LAB_DIR" > "$TMP_ROOT/rendered-a.yaml"
kubectl kustomize "$LAB_DIR" > "$TMP_ROOT/rendered-b.yaml"
cmp "$TMP_ROOT/rendered-a.yaml" "$TMP_ROOT/rendered-b.yaml"
echo "kubectl kustomize output deterministic across two offline renders."

echo "[7/8] Running existing secret-scan compatibility gates on lab and ADR directory..."
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$LAB_DIR"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$WORKSPACE_ROOT/02_ARCHITECTURE/adr"

echo "[8/8] Validating reference 57 exact file sections, diagrams, decision/lab/manifests/docs and map..."
python3 "$LAB_DIR/scripts/verify_reference_57.py"

echo "LOCAL VALIDATION PASSED: ADR-0022 decision boundary, real offline kustomize render, 17-resource isolation/security/RBAC/NetworkPolicy/Route/HPA/PDB validator, loopback probe smoke, scanners and reference 57 doc/map validation succeeded with NO OpenShift/Kubernetes cluster, Docker, or cloud/network call."
