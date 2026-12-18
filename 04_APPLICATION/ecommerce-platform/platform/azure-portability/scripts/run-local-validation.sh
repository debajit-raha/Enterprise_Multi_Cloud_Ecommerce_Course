#!/usr/bin/env bash
# Offline, no-cloud local validation for the reference 53 Azure portability slice.
# Uses local Python/stdlib contract tests and Terraform 1.17.2 with
# -backend=false + mock_provider "azurerm" {} only. It never configures Azure
# credentials, initializes a remote backend or runs plan/apply/destroy.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$PACKAGE_DIR/../../../.." && pwd)"
TF_ROOT="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform/environments/azure-dev"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/azpt-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python sources, checking shell syntax and Terraform formatting..."
python3 - "$PACKAGE_DIR" <<'PY'
from pathlib import Path
import sys

package = Path(sys.argv[1])
files = sorted(
    path
    for path in package.rglob("*.py")
    if "__pycache__" not in path.parts
)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
print(f"Python syntax compiled without bytecode writes for {len(files)} files.")
PY
bash -n "$PACKAGE_DIR/scripts/run-local-validation.sh"
terraform -chdir="$TF_ROOT" fmt -check -recursive

echo "[2/8] Scanning package and Azure Terraform root for secrets, markers, suppressions and residue..."
python3 "$PACKAGE_DIR/scripts/scan_project.py"

echo "[3/8] Running offline adapter contract and static guardrail tests..."
cd "$PACKAGE_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Running offline Terraform init(-backend=false), validate and mock-provider tests..."
TMP_TF_DATA="$TMP_ROOT/tfdata"
mkdir -p "$TMP_TF_DATA"
if [[ -n "${AZPT_PROVIDER_DATA_DIR:-}" && -d "${AZPT_PROVIDER_DATA_DIR}" ]]; then
  cp -R "${AZPT_PROVIDER_DATA_DIR}/." "$TMP_TF_DATA/"
  echo "Using pre-populated provider data directory from AZPT_PROVIDER_DATA_DIR."
else
  echo "No AZPT_PROVIDER_DATA_DIR supplied; Terraform may fetch pinned provider hashicorp/azurerm 5.16.0 into temp data dir (no Azure API call)."
fi
export TF_DATA_DIR="$TMP_TF_DATA"
terraform -chdir="$TF_ROOT" init -backend=false -input=false -lockfile=readonly -no-color
terraform -chdir="$TF_ROOT" validate -no-color
terraform -chdir="$TF_ROOT" test -no-color

echo "[5/8] Running existing offline Terraform structure and secret-scan compatibility gates..."
python3 "$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_ROOT"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$PACKAGE_DIR"

echo "[6/8] Checking portable contracts remain provider-neutral and non-equivalences are documented..."
python3 - "$PACKAGE_DIR" <<'PY'
from pathlib import Path
import json
import sys

package = Path(sys.argv[1])
sys.path.insert(0, str(package / "src"))
from azure_portability.contracts import (
    MessageBusPort,
    ObjectStoragePort,
    TelemetryPort,
    TokenProvider,
)
from azure_portability.azure_adapters import (
    AzureBlobStorageAdapter,
    AzureManagedIdentityTokenProvider,
    AzureMonitorObservabilityAdapter,
    AzureServiceBusAdapter,
    ServiceBusConfig,
)
from azure_portability.guardrails import CloudExecutionBlocked

assert ObjectStoragePort.__name__ == "ObjectStoragePort"
assert MessageBusPort.__name__ == "MessageBusPort"
assert TelemetryPort.__name__ == "TelemetryPort"
assert TokenProvider.__name__ == "TokenProvider"
fixture = json.loads((package / "fixtures" / "azure_portability_contract.json").read_text(encoding="utf-8"))
assert fixture["status"]["cloud_actions"] == "NOT EXECUTED"
assert fixture["status"]["cloud_verified"] is False
assert fixture["status"]["feature_parity_claimed"] is False
assert fixture["status"]["cross_cloud_equivalence_claimed"] is False
assert fixture["status"]["zero_cost_claimed"] is False
assert set(fixture["capabilities"]) == {"storage", "messaging", "identity", "observability", "relational"}
for capability in fixture["capabilities"].values():
    assert len(capability["non_equivalences"]) >= 3
for procedure in fixture["cloud_only_procedures"]:
    assert procedure["status"] == "NOT EXECUTED"
print("Contract fixture and provider-neutral ports passed; adapters are imported with no cloud calls.")
PY

echo "[7/8] Proving default Azure transports fail closed with no injected local transport..."
python3 - "$PACKAGE_DIR" <<'PY'
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

package = Path(sys.argv[1])
sys.path.insert(0, str(package / "src"))
from azure_portability.contracts import AccessToken, CloudExecutionBlocked, IdentityDescriptor
from azure_portability.azure_adapters import (
    AzureBlobStorageAdapter,
    AzureManagedIdentityTokenProvider,
    AzureServiceBusAdapter,
    ServiceBusConfig,
)
from azure_portability.guardrails import STORAGE_RESOURCE

now = datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)

class LocalOnlyTokenProvider:
    def get_token(self, resource: str) -> AccessToken:
        return AccessToken(
            token="local-contract-token-not-a-real-secret",
            resource=resource,
            expires_on=now + timedelta(hours=1),
        )

    def identity(self) -> IdentityDescriptor:
        return IdentityDescriptor(
            provider="azure-entra-id",
            credential_kind="user_assigned_managed_identity",
        )

checks = []

def expect_blocked(label, call):
    try:
        call()
    except CloudExecutionBlocked:
        checks.append(label)
        return
    raise SystemExit(f"{label} did not fail closed")

imds_provider = AzureManagedIdentityTokenProvider(clock=lambda: now)
expect_blocked("managed-identity IMDS default transport", lambda: imds_provider.get_token(STORAGE_RESOURCE))
blob = AzureBlobStorageAdapter(
    account_name="azptazuredevt6k2m9st",
    container_name="invoice-documents",
    token_provider=LocalOnlyTokenProvider(),
    clock=lambda: now,
)
expect_blocked("blob default HTTP transport", lambda: blob.put_object("invoices/probe.txt", b"synthetic"))
servicebus = AzureServiceBusAdapter(
    ServiceBusConfig(
        namespace="sb-azpt-azure-dev-t6k2m9",
        allowed_queues=frozenset({"orders-outbox"}),
    ),
    token_provider=LocalOnlyTokenProvider(),
    clock=lambda: now,
)
expect_blocked("servicebus default broker transport", lambda: servicebus.send("orders-outbox", b"synthetic"))
print(f"Fail-closed guard checks passed: {', '.join(checks)}; no Azure API call was made.")
PY

echo "[8/8] Validating reference 53 exact file sections, diagrams, residue and service map..."
python3 "$PACKAGE_DIR/scripts/verify_reference_53.py"

echo "LOCAL VALIDATION PASSED: Python syntax, scanner, contract/unit tests, Terraform fmt/init(-backend=false)/validate/mock-test, structure/secret gates, fixture honesty, fail-closed transports and reference 53 documentation/map validation succeeded with NO Azure/AWS/GCP cloud calls."
