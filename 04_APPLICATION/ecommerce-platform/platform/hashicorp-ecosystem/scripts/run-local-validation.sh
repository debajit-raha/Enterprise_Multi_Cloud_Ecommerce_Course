#!/usr/bin/env bash
# Offline/local-only validation for reference 58 HashiCorp ecosystem lab.
# No Docker daemon, HashiCorp product binaries, AWS credentials or cloud APIs.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$LAB_DIR/../../../.." && pwd)"
TF_ROOT="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform"
TF_LAB="$TF_ROOT/labs/58-hashicorp-ecosystem"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/hc58-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python, checking shell syntax and Terraform formatting..."
python3 - "$LAB_DIR" <<'PY'
from pathlib import Path
import sys

lab = Path(sys.argv[1])
files = sorted(path for path in lab.rglob("*.py") if "__pycache__" not in path.parts)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
print(f"Python syntax compiled for {len(files)} files.")
PY
bash -n "$LAB_DIR/scripts/run-local-validation.sh"
bash -n "$LAB_DIR/packer/install-components.sh"
terraform -chdir="$TF_ROOT" fmt -check -recursive

echo "[2/8] Scanning HashiCorp lab, Terraform modules and isolated root for secrets/state/markers/suppressions..."
python3 "$LAB_DIR/scripts/scan_project.py"

echo "[3/8] Running offline config/Terraform guardrail and unsafe-mutation tests..."
cd "$LAB_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Validating Terraform modules/lab offline and running mock-provider plan tests..."
PROVIDER_CACHE="${TF_PROVIDER_CACHE:-$TF_ROOT/environments/aws-dev/.terraform/providers}"
if [[ ! -d "$PROVIDER_CACHE" ]]; then
  echo "Terraform AWS provider cache not found at $PROVIDER_CACHE." >&2
  echo "Run the reference 45/46 offline init once (or set TF_PROVIDER_CACHE) before this offline gate." >&2
  exit 1
fi
mkdir -p "$TMP_ROOT/tfdata"
ln -s "$PROVIDER_CACHE" "$TMP_ROOT/tfdata/providers"
TF_DATA_DIR="$TMP_ROOT/tfdata" terraform -chdir="$TF_LAB" init -backend=false -input=false -lockfile=readonly -no-color > "$TMP_ROOT/tf-init.log"
TF_DATA_DIR="$TMP_ROOT/tfdata" terraform -chdir="$TF_LAB" validate -no-color | tee "$TMP_ROOT/tf-validate.log"
TF_DATA_DIR="$TMP_ROOT/tfdata" terraform -chdir="$TF_LAB" test -no-color | tee "$TMP_ROOT/tf-test.log"
grep -q "Success! 8 passed, 0 failed." "$TMP_ROOT/tf-test.log"
grep -q "Success! The configuration is valid." "$TMP_ROOT/tf-validate.log"

echo "[5/8] Running static ecosystem/module/config validator..."
python3 "$LAB_DIR/scripts/validate_ecosystem.py" --output "$TMP_ROOT/ecosystem-report.json" >/dev/null
python3 - "$TMP_ROOT/ecosystem-report.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["passed"] is True, report["errors"]
assert report["reference"] == "58" and report["local_lab_only"] is True
assert report["product_binaries_executed"] == "NOT EXECUTED"
assert report["cloud_actions"] == "NOT EXECUTED"
assert report["checks_passed"] >= 400
assert len(report["errors"]) == 0
print(
    f"Ecosystem validator passed: {report['checks_passed']} checks, 4 Terraform modules + isolated lab root, "
    "product binaries and cloud actions NOT EXECUTED."
)
PY

echo "[6/8] Running existing Terraform structure validator and secret-scan gates..."
python3 "$TF_ROOT/scripts/verify_terraform_structure.py"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$LAB_DIR"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/consul"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/hashicorp-packer"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/boundary"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT/modules/nomad-lab"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_LAB"

echo "[7/8] Re-running Terraform validation deterministically and checking no local cache/state residue..."
TF_DATA_DIR="$TMP_ROOT/tfdata" terraform -chdir="$TF_LAB" validate -no-color >/dev/null
for directory in "$TF_ROOT/modules/consul" "$TF_ROOT/modules/hashicorp-packer" "$TF_ROOT/modules/boundary" "$TF_ROOT/modules/nomad-lab" "$TF_LAB"; do
  if [[ -e "$directory/.terraform" ]]; then
    echo "Unexpected .terraform cache in $directory" >&2
    exit 1
  fi
  if find "$directory" -type f \( -name '*.tfstate' -o -name '*.tfstate.*' -o -name '*.tfplan' -o -name 'terraform.tfvars' -o -name 'backend.hcl' \) | grep -q .; then
    echo "Unexpected state/plan/tfvars/backend file in $directory" >&2
    exit 1
  fi
done
echo "No .terraform cache, tfstate, tfplan, tfvars or backend.hcl residue in new Terraform paths."

echo "[8/8] Validating reference 58 exact sections, diagrams, config/Terraform/Mermaid/map invariants..."
python3 "$LAB_DIR/scripts/verify_reference_58.py"

echo "LOCAL VALIDATION PASSED: reference 58 HashiCorp ecosystem configs, 4 Terraform modules, isolated lab root, 8 Terraform mock tests, unsafe-mutation tests, scanners, existing structure/secret gates and reference doc/map validation succeeded with NO Docker, HashiCorp product binary, AWS credential or cloud API call."
