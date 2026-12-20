#!/usr/bin/env bash
# Offline/local-only validation for reference 59 HashiCorp certification hands-on path.
# No Docker daemon, HashiCorp product binary, Packer build, AWS credential or cloud API.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$LAB_DIR/../../../.." && pwd)"
TF_ROOT="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform"
ECOSYSTEM_LAB="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/hc59-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python, checking shell syntax and Terraform formatting..."
python3 - "$LAB_DIR" <<'PY'
from pathlib import Path
import sys

lab = Path(sys.argv[1])
files = sorted(
    path for path in lab.rglob("*.py")
    if "__pycache__" not in path.parts and ".pytest_cache" not in path.parts
)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
print(f"Python syntax compiled for {len(files)} files.")
PY
bash -n "$LAB_DIR/scripts/run-local-validation.sh"
bash -n "$LAB_DIR/packer/install-cert-components.sh"
terraform -chdir="$TF_ROOT" fmt -check -recursive

echo "[2/8] Scanning certification lab, preserved Terraform integration modules and reference 58 lab root..."
python3 "$LAB_DIR/scripts/scan_project.py"

echo "[3/8] Running offline config/drill/planner/unsafe-mutation tests..."
cd "$LAB_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Running static certification lab and Terraform integration validators..."
python3 "$LAB_DIR/scripts/validate_certification_lab.py" --output "$TMP_ROOT/certification-report.json" >/dev/null
python3 - "$TMP_ROOT/certification-report.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["passed"] is True, report["errors"]
assert report["reference"] == "59" and report["local_lab_only"] is True
for key in (
    "product_binaries_executed",
    "docker_drills_executed",
    "packer_build_executed",
    "cloud_actions",
):
    assert report[key] == "NOT EXECUTED", (key, report[key])
assert report["checks_passed"] >= 350, report["checks_passed"]
assert len(report["errors"]) == 0
print(
    f"Certification validator passed: {report['checks_passed']} checks; "
    "product binaries, Docker drills, Packer build and cloud actions NOT EXECUTED."
)
PY
python3 "$LAB_DIR/scripts/validate_certification_lab.py" --check-policy-mutations > "$TMP_ROOT/policy-mutations.json"
python3 - "$TMP_ROOT/policy-mutations.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["passed"] is True, report["failed_mutations"]
print(f"Unsafe lab mutation self-test passed: {report['mutations_rejected']}/{report['mutations_tested']} rejected.")
PY
python3 "$LAB_DIR/scripts/validate_certification_lab.py" --check-terraform-integration > "$TMP_ROOT/terraform-integration.json"
python3 "$LAB_DIR/scripts/validate_certification_lab.py" --check-terraform-mutations > "$TMP_ROOT/terraform-mutations.json"
python3 - "$TMP_ROOT/terraform-integration.json" "$TMP_ROOT/terraform-mutations.json" <<'PY'
from pathlib import Path
import json
import sys

integration = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
mutations = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
assert integration["passed"] is True, integration["errors"]
assert integration["hashicorp_vault_module"] == "NOT CREATED"
assert integration["checks_passed"] >= 60, integration["checks_passed"]
assert mutations["passed"] is True, mutations["failed_mutations"]
print(
    f"Terraform integration contract passed: {integration['checks_passed']} checks; "
    f"unsafe integration mutations rejected {mutations['mutations_rejected']}/{mutations['mutations_tested']}; "
    "modules/hashicorp-vault remains NOT CREATED."
)
PY

echo "[5/8] Running read-only drill planner and checking no command execution/output drift..."
python3 "$LAB_DIR/scripts/plan_drills.py" > "$TMP_ROOT/drill-plan.txt"
python3 "$LAB_DIR/scripts/plan_drills.py" --product vault > "$TMP_ROOT/vault-plan.txt"
grep -q "STATUS: LOCAL/OFFLINE COMMAND PLAN ONLY — NOT EXECUTED" "$TMP_ROOT/drill-plan.txt"
grep -q "PRODUCT BINARIES / DOCKER / PACKER BUILD / PRODUCT RUNTIME / CLOUD ACTIONS: NOT EXECUTED" "$TMP_ROOT/drill-plan.txt"
for pair in "vault:VAULT" "consul:CONSUL" "packer:PACKER" "boundary:BOUNDARY" "nomad:NOMAD"; do
  product="${pair%%:*}"
  upper="${pair##*:}"
  grep -q "=== ${upper} —" "$TMP_ROOT/drill-plan.txt"
done
grep -q "vault lease revoke" "$TMP_ROOT/vault-plan.txt"
echo "Read-only planner emitted all 5 product plans with explicit NOT EXECUTED status."

echo "[6/8] Running existing Terraform structure validator and secret-scan gates..."
python3 "$TF_ROOT/scripts/verify_terraform_structure.py"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$LAB_DIR"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/consul"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/hashicorp-packer"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/boundary"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/nomad-lab"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/labs/58-hashicorp-ecosystem"

echo "[7/8] Checking cache/state/secret residue and Terraform integration isolation..."
for directory in "$LAB_DIR" "$TF_ROOT/modules/consul" "$TF_ROOT/modules/hashicorp-packer" "$TF_ROOT/modules/boundary" "$TF_ROOT/modules/nomad-lab" "$TF_ROOT/labs/58-hashicorp-ecosystem"; do
  if [[ -e "$directory/.terraform" ]]; then
    echo "Unexpected .terraform cache in $directory" >&2
    exit 1
  fi
  if find "$directory" -type f \( -name '*.tfstate' -o -name '*.tfstate.*' -o -name '*.tfplan' -o -name 'terraform.tfvars' -o -name 'backend.hcl' -o -name 'packer-manifest.json' -o -name 'crash.log' \) | grep -q .; then
    echo "Unexpected state/plan/tfvars/backend/manifest residue in $directory" >&2
    exit 1
  fi
done
if find "$LAB_DIR" -type d \( -name '__pycache__' -o -name '.pytest_cache' -o -name '.mypy_cache' \) | grep -q .; then
  echo "Unexpected Python cache residue in certification lab" >&2
  exit 1
fi
if find "$LAB_DIR" -type f \( -name '*.pyc' -o -name '*.pyo' -o -name '*.log' -o -name '*.sqlite' -o -name '*.sqlite3' \) | grep -q .; then
  echo "Unexpected cache/log/db residue in certification lab" >&2
  exit 1
fi
if [[ -e "$TF_ROOT/modules/hashicorp-vault" ]]; then
  echo "modules/hashicorp-vault must remain NOT CREATED in reference 59" >&2
  exit 1
fi
echo "No cache/state/plan/tfvars/backend/manifest/log residue; hashicorp-vault module remains NOT CREATED."

echo "[8/8] Re-validating preserved reference 58 and reference 59 exact sections/diagrams/map invariants..."
python3 "$ECOSYSTEM_LAB/scripts/verify_reference_58.py"
python3 "$LAB_DIR/scripts/verify_reference_59.py"

echo "LOCAL VALIDATION PASSED: reference 59 certification configs, catalogs, five NOT EXECUTED drill plans, planner, unsafe-mutation tests, Terraform integration guardrails, scanners, preserved reference 58 validation and reference 59 document/map validation succeeded with NO Docker, HashiCorp product binary, Packer build, AWS credential or cloud API call."
