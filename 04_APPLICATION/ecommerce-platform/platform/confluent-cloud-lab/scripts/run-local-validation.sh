#!/usr/bin/env bash
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PACKAGE_DIR"
export PYTHONDONTWRITEBYTECODE=1

MODE="${1:---full}"
if [[ "$MODE" != "--package-only" && "$MODE" != "--full" ]]; then
  echo "usage: $0 [--package-only|--full]" >&2
  exit 2
fi

echo "== [1/9] JSON contract parse =="
python3 - <<'PY'
import json
from pathlib import Path

config_dir = Path("config")
files = sorted(config_dir.glob("*.json"))
for path in files:
    with path.open("r", encoding="utf-8") as handle:
        json.load(handle)
print(f"JSON_PARSE_PASSED: {len(files)} config files parsed")
PY

echo "== [2/9] Python AST syntax check =="
python3 - <<'PY'
import ast
from pathlib import Path

count = 0
for path in sorted(Path(".").rglob("*.py")):
    if any(part in {"__pycache__", ".terraform"} for part in path.parts):
        continue
    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    count += 1
print(f"PYTHON_AST_PASSED: {count} Python files parsed without bytecode writes")
PY

echo "== [3/9] Shell syntax check =="
bash -n scripts/run-local-validation.sh
echo "SHELL_SYNTAX_PASSED: scripts/run-local-validation.sh"

echo "== [4/9] Terraform fmt check =="
if ! command -v terraform >/dev/null 2>&1; then
  echo "terraform command not found; formatting check cannot run" >&2
  exit 1
fi
terraform fmt -check -recursive .
echo "TERRAFORM_FMT_CHECK_PASSED: recursive format clean (no init/validate/plan/apply/destroy run)"

echo "== [5/9] Secret/marker/residue scan =="
python3 scripts/scan_project.py

echo "== [6/9] Contract, Terraform, schema, identity and plan validation =="
python3 scripts/validate_cloud_contracts.py

echo "== [7/9] Deterministic offline scenarios and static audit =="
python3 scripts/run_cloud_lab_plan.py

echo "== [8/9] Offline unit tests =="
PYTHONPATH=src python3 -m unittest discover -s tests

echo "== [9/9] Documentation/reference verifier =="
if [[ "$MODE" == "--package-only" ]]; then
  echo "SKIPPED for --package-only; full run verifies the reference document and service map."
else
  python3 scripts/verify_reference_62.py
fi

echo "== Final hygiene scan =="
python3 scripts/scan_project.py
echo "REFERENCE 62 LOCAL VALIDATION PASSED ($MODE); all cloud actions remain NOT EXECUTED."
