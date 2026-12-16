#!/usr/bin/env bash
# Reference 50: real local Terraform Associate/Operations hands-on labs.
# Uses ONLY built-in terraform_data resources in temporary directories (no AWS provider, no cloud,
# no credentials, no cost). Leaves no state/plan files in the repository.
set -euo pipefail

TF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LABS="$TF_DIR/labs/50-certification"
WORK="$(mktemp -d)"
cleanup() {
  rm -rf "$WORK"
}
trap cleanup EXIT

pass() { echo "OK: $1"; }
fail() { echo "FAIL: $1" >&2; exit 1; }

echo "== Lab 01: init/validate/fmt/plan/apply/outputs/locals/variables/provisioner-free basics =="
mkdir -p "$WORK/lab01"
cp -R "$LABS/lab-01-basics/." "$WORK/lab01/"
(
  cd "$WORK/lab01"
  terraform fmt -check -recursive
  terraform init -input=false >/dev/null
  terraform validate >/dev/null
  TEST_OUT="$(terraform test 2>&1)"
  echo "$TEST_OUT" | grep -q "3 passed, 0 failed"
  terraform plan -input=false -out=tfplan >/dev/null
  terraform apply -auto-approve -input=false tfplan >/dev/null
  test "$(terraform output -raw greeting)" = "hello-catalog"
  terraform output -json | python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["summary"]["value"]["service"]=="catalog"'
  terraform state list | grep -qx 'terraform_data.greeting'
  test "$(echo 'upper("abc")' | terraform console 2>/dev/null)" = '"ABC"'
  if terraform plan -input=false -var environment=prod >/dev/null 2>&1; then
    echo "validation drill unexpectedly passed" >&2; exit 1
  fi
)
pass "lab-01 basics: fmt/init/validate/plan/apply, outputs, locals, console, state list, invalid environment rejected"

echo "== Lab 02: reusable module composition + module terraform test =="
mkdir -p "$WORK/lab02"
cp -R "$LABS/lab-02-modules/." "$WORK/lab02/"
cp -R "$LABS/modules" "$WORK/modules"
(
  cd "$WORK/lab02"
  terraform fmt -check -recursive
  terraform init -input=false >/dev/null
  terraform validate >/dev/null
  terraform test >/dev/null
  terraform plan -input=false -out=tfplan >/dev/null
  terraform apply -auto-approve -input=false tfplan >/dev/null
  test "$(terraform output -raw module_message)" = "ECOMMERCE-CATALOG-LAB"
)
pass "lab-02 modules: module composition + terraform test + apply output ECOMMERCE-CATALOG-LAB"

echo "== Lab 03: refactoring module.old -> module.new with moved block (no destroy/create) =="
mkdir -p "$WORK/lab03/lab-03-refactor/stage1" "$WORK/lab03/modules"
cp -R "$LABS/modules/naming" "$WORK/lab03/modules/naming"
cp "$LABS/lab-03-refactor/stage1/main.tf" "$WORK/lab03/lab-03-refactor/stage1/main.tf"
(
  cd "$WORK/lab03/lab-03-refactor/stage1"
  terraform init -input=false >/dev/null
  terraform apply -auto-approve -input=false >/dev/null
  terraform state list | grep -q 'module.old.terraform_data.name'
  cp "$LABS/lab-03-refactor/stage2/main.tf" main.tf
  terraform init -input=false >/dev/null
  terraform plan -input=false -out=move.tfplan >/dev/null
  terraform show -json move.tfplan > move.json
  python3 - <<'PY'
import json
p = json.load(open('move.json'))
changes = p.get('resource_changes', [])
assert changes, 'no resource_changes in moved plan'
for rc in changes:
    assert rc['change']['actions'] == ['no-op'], rc
    assert rc.get('previous_address') == 'module.old.terraform_data.name', rc
PY
  terraform apply -auto-approve -input=false move.tfplan >/dev/null
  terraform state list | grep -q 'module.new.terraform_data.name'
  ! terraform state list | grep -q 'module.old.terraform_data.name'
  test "$(terraform output -raw full_name)" = "ECOMMERCE-ORDER-DEV"
  terraform plan -input=false -detailed-exitcode >/dev/null
)
pass "lab-03 moved: state moved module.old -> module.new with no-op actions and no recreation"

echo "== Lab 04: depends_on, precondition, check block, local-exec provisioner, negative precondition drill =="
mkdir -p "$WORK/lab04"
cp -R "$LABS/lab-04-lifecycle/." "$WORK/lab04/"
(
  cd "$WORK/lab04"
  terraform fmt -check -recursive
  terraform init -input=false >/dev/null
  terraform validate >/dev/null
  terraform apply -auto-approve -input=false >/dev/null
  test -f provisioned.txt
  test "$(cat provisioned.txt)" = "local-exec-provisioned"
  test "$(terraform output -raw second_output)" = "beta"
  if terraform plan -input=false -var fail_precondition=true >neg.log 2>&1; then
    echo "precondition negative drill unexpectedly passed" >&2; exit 1
  fi
  grep -q "precondition intentionally failed" neg.log
)
pass "lab-04 lifecycle: depends_on/precondition/check/provisioner worked and negative precondition failed as expected"

echo "== Lab 05: workspaces isolation, refresh-only, replace plan, destroy =="
mkdir -p "$WORK/lab05"
cp -R "$LABS/lab-01-basics/." "$WORK/lab05/"
(
  cd "$WORK/lab05"
  terraform init -input=false >/dev/null
  terraform apply -auto-approve -input=false >/dev/null
  terraform plan -refresh-only -detailed-exitcode -input=false >/dev/null
  terraform plan -input=false -replace=terraform_data.greeting -out=replace.tfplan >/dev/null
  terraform workspace new cert-lab >/dev/null
  test "$(terraform workspace show)" = "cert-lab"
  test -z "$(terraform state list 2>/dev/null || true)"
  test "$(terraform output -raw greeting 2>/dev/null || true)" != "hello-catalog"
  terraform apply -auto-approve -input=false >/dev/null
  test "$(terraform output -raw greeting)" = "hello-catalog"
  terraform workspace select default >/dev/null
  test "$(terraform output -raw greeting)" = "hello-catalog"
  terraform workspace select cert-lab >/dev/null
  terraform destroy -auto-approve -input=false >/dev/null
  terraform workspace select default >/dev/null
  terraform destroy -auto-approve -input=false >/dev/null
  terraform workspace delete cert-lab >/dev/null
)
pass "lab-05 state/workspaces: separate state per workspace, refresh-only exit 0, replace plan, destroy clean"

echo "== Lab 06: terraform test plan assertions + validation-failure drill =="
mkdir -p "$WORK/lab06"
cp -R "$LABS/lab-05-testing/." "$WORK/lab06/"
(
  cd "$WORK/lab06"
  terraform fmt -check -recursive
  terraform init -input=false >/dev/null
  terraform validate >/dev/null
  OUT="$(terraform test 2>&1)"
  echo "$OUT" | grep -q "3 passed, 0 failed"
)
pass "lab-06 testing: terraform test 3 passed, 0 failed including expect_failures validation drill"

echo "== Lab 07: repository Terraform structure + OPA/Conftest + TFLint + existing validation gate =="
if [[ "${CERT_SKIP_POLICY:-0}" != "1" ]]; then
  "$TF_DIR/scripts/validate-terraform-policy.sh" >"$WORK/policy.log" 2>&1 || { tail -80 "$WORK/policy.log" >&2; fail "policy/structure gate failed"; }
  grep -q "OK: reference 49 Terraform structure, policy and scanner validation passed" "$WORK/policy.log"
  pass "policy/scanners: structure validator, Conftest positive/negative, TFLint, 3+9 mock tests, runtime contract, secret scan passed"
else
  python3 "$TF_DIR/scripts/verify_terraform_structure.py"
  pass "policy/scanners skipped full run by CERT_SKIP_POLICY=1 (structure validator still passed)"
fi

echo "OK: reference 50 Terraform certification labs passed (local terraform_data only; NO AWS provider/credentials/cloud apply)"
