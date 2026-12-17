#!/usr/bin/env bash
# Offline, no-AWS local validation for the isolated ADR-0010 CDK lab.
# This script never runs cdk bootstrap, diff, deploy or destroy.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo "[1/7] Installing pinned dependencies from the offline npm cache..."
npm ci --offline --ignore-scripts --no-audit --no-fund

echo "[2/7] Compiling TypeScript..."
npm run build

echo "[3/7] Running CDK assertion/unit tests and deterministic snapshot test..."
node --test test/*.test.js

TMP_OUT="$(mktemp -d "${TMPDIR:-/tmp}/ecom-cdk-lab-synth.XXXXXX")"
cleanup() {
  rm -rf "$TMP_OUT"
}
trap cleanup EXIT

echo "[4/7] Synthesizing the environment-agnostic template without AWS credentials..."
env -u AWS_PROFILE -u AWS_DEFAULT_PROFILE -u AWS_SESSION_TOKEN -u AWS_ACCESS_KEY_ID -u AWS_SECRET_ACCESS_KEY -u AWS_SECURITY_TOKEN \
  AWS_EC2_METADATA_DISABLED=true CDK_DEFAULT_ACCOUNT= CDK_DEFAULT_REGION= \
  ./node_modules/.bin/cdk synth --no-notices --output "$TMP_OUT" >/dev/null

TEMPLATE="$TMP_OUT/EcomCdkLab-aws-cdk-lab.template.json"
test -f "$TEMPLATE"

echo "[5/7] Validating the synthesized template against ADR-0010 boundaries..."
python3 scripts/validate_template.py "$TEMPLATE"

echo "[6/7] Scanning project files for secrets, markers and suppressions..."
python3 scripts/scan_project.py "$PROJECT_DIR"

echo "[7/7] Verifying reference 51 full-file sections, diagrams, turn record and map pointer..."
python3 scripts/verify_reference_51.py

echo "LOCAL VALIDATION PASSED: offline install, build, 12 tests, synth, template guardrails, project scan and reference 51 doc validation succeeded."
