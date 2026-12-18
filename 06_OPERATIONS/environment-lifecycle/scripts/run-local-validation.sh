#!/usr/bin/env bash
# Offline, no-cloud local validation for the environment lifecycle controller.
# It uses only a temporary state root and loopback synthetic probe; it never
# invokes AWS, Terraform cloud operations or Docker.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "[1/8] Compiling Python and checking shell wrapper syntax..."
python3 -m py_compile lifecycle.py probe_server.py tests/test_lifecycle.py \
  scripts/scan_project.py scripts/verify_reference_52.py
bash -n bin/env scripts/run-local-validation.sh

echo "[2/8] Scanning project files for secrets, markers and suppressions..."
python3 scripts/scan_project.py "$PROJECT_DIR"

echo "[3/8] Running offline unit/integration tests..."
python3 -m unittest discover -s tests -p 'test_*.py'

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/env-lifecycle-validation.XXXXXX")"
export ECOMMERCE_LIFECYCLE_STATE_ROOT="$TMP_ROOT/state"
cleanup() {
  if [[ -f "$TMP_ROOT/state/local/local-demo/lifecycle-state.json" ]]; then
    ./bin/env down -e local-demo --confirm local-demo >/dev/null 2>&1 || true
  fi
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

PORT="$(python3 - <<'PY'
import socket
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.bind(("127.0.0.1", 0))
    print(sock.getsockname()[1])
PY
)"

echo "[4/8] Local lifecycle check, plan, up, status, logs and test suites..."
./bin/env check -e local-demo
./bin/env plan -e local-demo --port "$PORT"
./bin/env up -e local-demo --confirm local-demo --port "$PORT"
./bin/env status -e local-demo
./bin/env logs -e local-demo --lines 4
./bin/env test -e local-demo --suite contract
./bin/env test -e local-demo --suite integration

echo "[5/8] residual-check, typed down, evidence preservation and recreate..."
./bin/env residual-check -e local-demo
./bin/env down -e local-demo --confirm local-demo
./bin/env status -e local-demo
./bin/env residual-check -e local-demo
./bin/env up -e local-demo --confirm local-demo --port "$PORT"
./bin/env status -e local-demo
./bin/env down -e local-demo --confirm local-demo

echo "[6/8] retain-demo-data persistence snapshot and restart..."
./bin/env up -e local-demo --persistence retain-demo-data --confirm local-demo --port "$PORT"
STATE_DIR="$TMP_ROOT/state/local/local-demo"
printf 'synthetic retained note\n' > "$STATE_DIR/runtime/data/retained-note.txt"
./bin/env down -e local-demo --persistence retain-demo-data --confirm local-demo
python3 - "$STATE_DIR" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1]) / "retained-data"
if not any(root.rglob("retained-note.txt")):
    raise SystemExit("retained-demo-data snapshot missing")
if (Path(sys.argv[1]) / "runtime").exists():
    raise SystemExit("runtime directory should be removed after retain down")
PY
./bin/env residual-check -e local-demo --persistence retain-demo-data --no-save

echo "[7/8] Refusals and fail-closed cloud guards (no AWS calls)..."
if ./bin/env plan -e production >/dev/null 2>&1; then
  echo "production environment was not refused" >&2
  exit 1
fi
if env -u ALLOW_CLOUD_READ -u ALLOW_CLOUD_LIFECYCLE -u LIFECYCLE_EXPECTED_ACCOUNT_ID \
    -u LIFECYCLE_EXPIRY \
    ./bin/env plan -e aws-dev >/dev/null 2>&1; then
  echo "aws-dev cloud plan was not blocked by missing guard" >&2
  exit 1
fi
if [[ -e "$TMP_ROOT/state/aws-dev" ]]; then
  echo "cloud guard failure created cloud state unexpectedly" >&2
  exit 1
fi
echo "Refusal/guard checks passed: production refused, aws-dev failed closed before any AWS call."

echo "[8/8] Validating reference 52 exact file sections, diagrams, map and pointer..."
python3 scripts/verify_reference_52.py

echo "LOCAL VALIDATION PASSED: py_compile/bash syntax, project scan, unit tests, local check/plan/up/status/logs/test/residual/down/recreate, retain-demo-data snapshot, production refusal, cloud guard fail-closed and reference 52 validation succeeded (no cloud calls)."
