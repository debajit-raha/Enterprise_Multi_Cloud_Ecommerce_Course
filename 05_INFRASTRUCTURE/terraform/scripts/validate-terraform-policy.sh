#!/usr/bin/env bash
# Reference 49 offline Terraform engineering/policy/scanner validation.
# Runs fmt check, structure validator, OPA/Conftest positive + negative fixtures,
# TFLint built-in rules, then the existing local fmt/validate/mock-test/secret gate.
# NEVER runs terraform plan/apply/import against AWS; no cloud credentials needed.
set -euo pipefail

TF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$TF_DIR"

CONFTEST_IMAGE="openpolicyagent/conftest@sha256:0e77cdf7c1fcde035f3c579e4aaa6664ee2a8be5777eaa9af9f520cdd02280c0"
TFLINT_IMAGE="ghcr.io/terraform-linters/tflint@sha256:65b9944a9274c4989492c1d79998c2801664bf8a55fddb4bd3a9e6d73a006ddc"

echo "== Reference 49: Terraform engineering structure validator =="
python3 "$TF_DIR/scripts/verify_terraform_structure.py"

echo "== Reference 49: terraform fmt -check -recursive =="
terraform fmt -check -recursive

echo "== Reference 49: OPA/Conftest policies on Terraform HCL (positive; must pass) =="
mapfile -t TF_FILES < <(find . -name '*.tf' -not -path './.terraform/*' -not -path '*/.terraform/*' -not -path './policies/testdata/*' | sort)
if [[ "${#TF_FILES[@]}" -eq 0 ]]; then
  echo "No Terraform files found" >&2
  exit 1
fi
docker run --rm -v "$TF_DIR:/workspace" -w /workspace "$CONFTEST_IMAGE" \
  test --parser hcl2 --policy policies --all-namespaces "${TF_FILES[@]}"

echo "== Reference 49: Conftest negative fixture (must fail and report expected violations) =="
NEG_OUT="$(mktemp)"
if docker run --rm -v "$TF_DIR:/workspace" -w /workspace "$CONFTEST_IMAGE" \
  test --parser hcl2 --policy policies --all-namespaces \
  policies/testdata/insecure.tf.fixture policies/testdata/backend_insecure.tf.fixture >"$NEG_OUT" 2>&1; then
  echo "ERROR: insecure policy fixture unexpectedly passed" >&2
  cat "$NEG_OUT" >&2
  rm -f "$NEG_OUT"
  exit 1
fi
for expected in \
  "RDS bad must set publicly_accessible = false" \
  "S3 public access block bad must set all four block flags true" \
  "KMS key bad must enable_key_rotation = true" \
  "Security group ingress rule bad must not expose databases/admin ports to 0.0.0.0/0" \
  "API Gateway route bad must require JWT except GET /health" \
  "WAF bad block custom_response must return HTTP 429" \
  "S3 Terraform backend must set use_lockfile = true"; do
  if ! grep -qF "$expected" "$NEG_OUT"; then
    echo "ERROR: negative fixture missed expected finding: $expected" >&2
    cat "$NEG_OUT" >&2
    rm -f "$NEG_OUT"
    exit 1
  fi
done
rm -f "$NEG_OUT"
echo "OK: Conftest negative fixture correctly rejected insecure RDS/S3/KMS/SG/route/WAF/backend config"

echo "== Reference 49: TFLint built-in rules (pinned image; no external plugins) =="
docker run --rm -v "$TF_DIR:/workspace" -w /workspace "$TFLINT_IMAGE" --recursive
echo "OK: TFLint reported 0 warnings/errors"

echo "== Reference 45+46+49: existing local fmt/init(-backend=false)/validate/mock-test/secret gate =="
"$TF_DIR/scripts/validate-terraform.sh"

echo "OK: reference 49 Terraform structure, policy and scanner validation passed (NO terraform plan/apply against AWS executed)"
