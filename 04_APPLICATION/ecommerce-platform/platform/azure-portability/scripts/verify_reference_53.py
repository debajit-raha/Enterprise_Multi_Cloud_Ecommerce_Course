#!/usr/bin/env python3
"""Offline validator for reference 53 documentation and portability slice.

Checks exact full-file sections, required headings/disclosures, 10 numbered
high-contrast Mermaid diagrams, fixture honesty, Terraform isolation/security
guardrails, clean state/cache hygiene, and service-map row/pointer invariants.
It never calls Azure, AWS, GCP, Terraform cloud operations or the network.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
FIXTURE_PATH = PACKAGE_ROOT / "fixtures" / "azure_portability_contract.json"
TF_RELATIVE = Path("05_INFRASTRUCTURE/terraform/environments/azure-dev")
TF_ROOT = WORKSPACE_ROOT / TF_RELATIVE

TERRAFORM_FILES = [
    f"{TF_RELATIVE}/.terraform.lock.hcl",
    f"{TF_RELATIVE}/README.md",
    f"{TF_RELATIVE}/backend.hcl.example",
    f"{TF_RELATIVE}/backend.tf",
    f"{TF_RELATIVE}/data.tf",
    f"{TF_RELATIVE}/identity.tf",
    f"{TF_RELATIVE}/locals.tf",
    f"{TF_RELATIVE}/messaging.tf",
    f"{TF_RELATIVE}/network.tf",
    f"{TF_RELATIVE}/observability.tf",
    f"{TF_RELATIVE}/outputs.tf",
    f"{TF_RELATIVE}/providers.tf",
    f"{TF_RELATIVE}/terraform.tfvars.example",
    f"{TF_RELATIVE}/tests/azure_plan.tftest.hcl",
    f"{TF_RELATIVE}/variables.tf",
    f"{TF_RELATIVE}/versions.tf",
]
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/azure-portability"
PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/fixtures/azure_portability_contract.json",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_53.py",
    f"{PACKAGE_RELATIVE}/src/azure_portability/__init__.py",
    f"{PACKAGE_RELATIVE}/src/azure_portability/azure_adapters.py",
    f"{PACKAGE_RELATIVE}/src/azure_portability/contracts.py",
    f"{PACKAGE_RELATIVE}/src/azure_portability/guardrails.py",
    f"{PACKAGE_RELATIVE}/tests/test_azure_portability.py",
]
EXPECTED_FILES = TERRAFORM_FILES + PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 53 — Multi-Cloud Azure Portability Slice: Provider-Native Terraform, Adapters, Contract Tests and Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud-only procedure (documented only, NOT EXECUTED)",
    "## Turn record / chat transcript",
]
FILE_SECTION_PATTERN = re.compile(
    r"^### File \d+ — `(?P<path>[^`]+)`[^\n]*\n\n"
    r".*?\n\n"
    r"````[A-Za-z0-9_-]*\n"
    r"(?P<content>.*?)\n"
    r"````\n",
    re.M | re.S,
)
REQUIRED_DISCLOSURES = [
    "NOT EXECUTED",
    "local/offline",
    "azure-dev",
    "env/azure-dev/terraform.tfstate",
    "env/aws-dev/terraform.tfstate",
    "env/gcp-dev/terraform.tfstate",
    "hashicorp/azurerm",
    "5.16.0",
    "10.53.0.0/16",
    "10.20.0.0/16",
    "10.52.0.0/16",
    "Azure Blob Storage",
    "Azure Service Bus",
    "Microsoft Entra ID",
    "managed identity",
    "OIDC",
    "Azure Database for PostgreSQL Flexible Server",
    "Azure Monitor",
    "Application Insights",
    "Log Analytics",
    "IMDS",
    "169.254.169.254",
    "candidate",
    "non-equivalences",
    "feature parity",
    "cross-cloud equivalence",
    "zero cost",
    "budget",
    "approval",
    "typed",
    "Python 3.12.12",
    "Terraform 1.17.2",
    "reference 52",
    "reference 54",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 53 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
    for index, error in enumerate(errors, start=1):
        print(f"  {index:02d}. {error}", file=sys.stderr)
    return 1


def table_width_errors(text: str, label: str) -> list[str]:
    errors: list[str] = []
    in_fence = False
    in_table = False
    expected = 0
    start_line = 0
    for line_number, line in enumerate(text.splitlines(), start=1):
        if line.startswith("```"):
            in_fence = not in_fence
            in_table = False
            expected = 0
            continue
        if in_fence:
            continue
        if line.startswith("|"):
            count = line.count("|")
            if not in_table:
                in_table = True
                expected = count
                start_line = line_number
            elif count != expected:
                errors.append(
                    f"{label}:{line_number}: table starting line {start_line} has {count} "
                    f"pipe characters, expected {expected}"
                )
        else:
            in_table = False
            expected = 0
    return errors


def validate_doc() -> tuple[list[str], int, int]:
    errors: list[str] = []
    if not DOC_PATH.is_file():
        return [f"reference doc missing: {DOC_PATH}"], 0, 0
    doc = DOC_PATH.read_text(encoding="utf-8")

    for heading in REQUIRED_HEADINGS:
        if heading not in doc:
            errors.append(f"missing required heading: {heading}")

    last_turn_record = doc.rfind("## Turn record / chat transcript")
    if last_turn_record < 0:
        errors.append("turn record heading missing")
    elif doc[last_turn_record + 2:].find("\n## ") >= 0:
        errors.append("turn record must be the final H2 section of the document")

    sections = list(FILE_SECTION_PATTERN.finditer(doc))
    documented_paths = [match.group("path") for match in sections]
    if documented_paths != EXPECTED_FILES:
        errors.append(
            "full-file section list/order mismatch: "
            f"documented={documented_paths} expected={EXPECTED_FILES}"
        )
    for match in sections:
        relative = match.group("path")
        actual_path = WORKSPACE_ROOT / relative
        if not actual_path.is_file():
            errors.append(f"documented file does not exist: {relative}")
            continue
        actual = actual_path.read_text(encoding="utf-8")
        captured = match.group("content")
        if not actual.endswith("\n"):
            errors.append(f"actual file must end with newline for exact section comparison: {relative}")
            continue
        if captured + "\n" != actual:
            errors.append(f"full-file section differs from actual file: {relative}")

    if len(sections) != len(EXPECTED_FILES):
        errors.append(
            f"expected {len(EXPECTED_FILES)} exact file sections, found {len(sections)}"
        )

    mermaid_blocks = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    diagram_headings = re.findall(r"^### Diagram 53\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, "
            f"{len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != REQUIRED_MERMAID_COUNT:
        errors.append(
            f"expected {REQUIRED_MERMAID_COUNT} Mermaid diagrams, found {len(mermaid_blocks)}"
        )
    numbered = [int(number) for number in diagram_headings]
    if numbered != list(range(1, len(mermaid_blocks) + 1)):
        errors.append(f"Mermaid diagram headings must be numbered sequentially from 1: {numbered}")
    for index, block in enumerate(mermaid_blocks, start=1):
        if "classDef" not in block:
            errors.append(f"Mermaid diagram {index} is missing high-contrast classDef styling")
        if "%%{init:" not in block:
            errors.append(f"Mermaid diagram {index} is missing the high-contrast init theme")
        flow_decl = re.search(r"^\s*(flowchart|graph)\s", block, re.M)
        class_decl = block.find("classDef")
        if not flow_decl:
            errors.append(f"Mermaid diagram {index} has no flowchart declaration")
        elif class_decl >= 0 and flow_decl.start() > class_decl:
            errors.append(f"Mermaid diagram {index} must declare flowchart before classDef")
        if not re.search(r"\b[A-Z]{1,3}\d+\b", block):
            errors.append(f"Mermaid diagram {index} has no numbered nodes")

    for phrase in REQUIRED_DISCLOSURES:
        if phrase not in doc:
            errors.append(f"missing required honest disclosure/topic: {phrase}")

    placeholder_marker = "PLACE" + "HOLDER"
    if placeholder_marker in doc:
        errors.append(f"document still contains a {placeholder_marker} marker")

    for marker in ("TO" + "DO", "FIX" + "ME", "HA" + "CK"):
        if marker in doc:
            errors.append(f"document contains forbidden task marker: {marker}")
    for suppression in ("# no" + "qa", "# type: " + "ignore", "@Suppress" + "Warnings"):
        if suppression in doc:
            errors.append(f"document contains forbidden suppression: {suppression}")

    errors.extend(table_width_errors(doc, "doc 53"))
    return errors, len(sections), len(mermaid_blocks)


def validate_terraform_root() -> list[str]:
    errors: list[str] = []
    if not TF_ROOT.is_dir():
        return [f"Azure Terraform root missing: {TF_ROOT}"]
    expected = {Path(relative).relative_to(TF_RELATIVE).as_posix() for relative in TERRAFORM_FILES}
    actual: set[str] = set()
    for path in TF_ROOT.rglob("*"):
        relative_parts = path.relative_to(TF_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache"} for part in relative_parts):
            errors.append(f"cache residue in Azure Terraform root: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if ".terraform" in relative_parts:
            errors.append(f".terraform residue in Azure Terraform root: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(TF_ROOT).as_posix()
        actual.add(relative)
        if path.name in {"terraform.tfvars", "backend.hcl", "crash.log"}:
            errors.append(f"forbidden local state/secret file in Azure root: {relative}")
        if path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
            errors.append(f"forbidden state/plan file in Azure root: {relative}")
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"missing Azure Terraform files: {missing}")
    if extra:
        errors.append(f"unexpected files in Azure Terraform root: {extra}")

    def text(name: str) -> str:
        path = TF_ROOT / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    versions = text("versions.tf")
    for token in (
        'required_version = ">= 1.10.0"',
        'source  = "hashicorp/azurerm"',
        'version = "= 5.16.0"',
    ):
        if token not in versions:
            errors.append(f"versions.tf missing: {token}")
    lock = text(".terraform.lock.hcl")
    for token in ("registry.terraform.io/hashicorp/azurerm", 'version     = "5.16.0"', "h1:"):
        if token not in lock:
            errors.append(f".terraform.lock.hcl missing: {token}")
    if lock.count("zh:") < 8:
        errors.append(".terraform.lock.hcl must pin provider platform checksum entries")

    providers = text("providers.tf")
    for token in (
        "storage_use_azuread = true",
        "prevent_deletion_if_contains_resources = true",
    ):
        if token not in providers:
            errors.append(f"providers.tf missing guardrail: {token}")
    for forbidden in ("access_key", "client_secret", "arm_client_secret"):
        if forbidden in providers:
            errors.append(f"providers.tf must not embed credential field: {forbidden}")

    backend = text("backend.tf")
    for token in (
        'backend "azurerm"',
        'key              = "env/azure-dev/terraform.tfstate"',
        "use_azuread_auth = true",
        "use_oidc         = true",
    ):
        if token not in backend:
            errors.append(f"backend.tf missing isolation/OIDC setting: {token}")
    for forbidden in ("env/aws-dev/terraform.tfstate", "env/gcp-dev/terraform.tfstate", 'backend "s3"'):
        if forbidden in backend:
            errors.append(f"backend.tf must not share other cloud state: {forbidden}")
    backend_example = text("backend.hcl.example")
    for token in ("resource_group_name", "storage_account_name", "container_name", "subscription_id", "tenant_id"):
        if token not in backend_example:
            errors.append(f"backend.hcl.example missing: {token}")

    variables = text("variables.tf")
    for token in (
        'var.environment == "azure-dev"',
        'var.data_class == "synthetic"',
        'contains(["eastus", "westus2", "westus3", "westeurope", "northeurope"], var.location)',
        "var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 100",
        "var.postgres_storage_mb >= 32768 && var.postgres_storage_mb <= 131072",
        "length(distinct(var.database_names)) == length(var.database_names)",
        'can(regex("^[0-9]{4}-[0-9]{2}-01T00:00:00Z$", var.budget_start_date))',
        'contains(["B_Standard_B1ms", "B_Standard_B2s"], var.postgres_sku_name)',
    ):
        if token not in variables:
            errors.append(f"variables.tf missing validation guardrail: {token}")

    locals_text = text("locals.tf")
    for tag in ("env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"):
        if not re.search(rf"^\s*{re.escape(tag)}\s*=", locals_text, re.M):
            errors.append(f"locals.tf missing required common tag: {tag}")
    for token in (
        'storage_public_network_access          = "Disabled"',
        "storage_shared_access_key_enabled      = false",
        "storage_https_only                     = true",
        'storage_min_tls_version                = "TLS1_2"',
        'servicebus_sku                         = "Premium"',
        "servicebus_public_network_access       = false",
        "servicebus_local_auth_enabled          = false",
        "postgres_public_network_access_enabled = false",
        "postgres_entra_auth_enabled            = true",
        "postgres_password_auth_enabled         = false",
    ):
        if token not in locals_text:
            errors.append(f"locals.tf missing guardrail: {token}")

    network = text("network.tf")
    for token in (
        "privatelink.postgres.database.azure.com",
        "privatelink.blob.core.windows.net",
        "privatelink.servicebus.windows.net",
        'name    = "Microsoft.DBforPostgreSQL/flexibleServers"',
        'resource "azurerm_private_endpoint" "blob"',
        'resource "azurerm_private_endpoint" "servicebus"',
        'subresource_names              = ["blob"]',
        'subresource_names              = ["namespace"]',
        'default_outbound_access_enabled = false',
        'private_endpoint_network_policies = "NetworkSecurityGroupEnabled"',
        'source_address_prefix       = "Internet"',
        'access                      = "Deny"',
    ):
        if token not in network:
            errors.append(f"network.tf missing private/deny guardrail: {token}")
    if "0.0.0.0/0" in network:
        errors.append("network.tf must not contain 0.0.0.0/0")

    data = text("data.tf")
    for token in (
        "min_tls_version                   = local.guardrails.storage_min_tls_version",
        "https_traffic_only_enabled        = local.guardrails.storage_https_only",
        "public_network_access             = local.guardrails.storage_public_network_access",
        "shared_access_key_enabled         = local.guardrails.storage_shared_access_key_enabled",
        "default_to_oauth_authentication   = true",
        "local_user_enabled                = false",
        'default_action = "Deny"',
        "public_network_access_enabled = local.guardrails.postgres_public_network_access_enabled",
        "delegated_subnet_id           = azurerm_subnet.postgres.id",
        "private_dns_zone_id           = azurerm_private_dns_zone.postgres.id",
        "active_directory_auth_enabled = local.guardrails.postgres_entra_auth_enabled",
        "password_auth_enabled         = local.guardrails.postgres_password_auth_enabled",
        'resource "azurerm_postgresql_flexible_server_active_directory_administrator" "this"',
        'for_each  = toset(var.database_names)',
        "delete_after_days_since_modification_greater_than = var.blob_retention_days",
    ):
        if token not in data:
            errors.append(f"data.tf missing private/Entra guardrail: {token}")
    for forbidden in ("administrator_password", "postgres_admin_password"):
        if forbidden in data:
            errors.append(f"data.tf must not contain static database password field: {forbidden}")

    messaging = text("messaging.tf")
    for token in (
        "sku                           = local.guardrails.servicebus_sku",
        "local_auth_enabled            = local.guardrails.servicebus_local_auth_enabled",
        "public_network_access_enabled = local.guardrails.servicebus_public_network_access",
        'name                                    = "orders-outbox"',
        'name                                    = "notifications-dispatch"',
        'name                                    = "ecommerce-events"',
        'name                                      = "catalog-projection"',
        'name                                      = "order-audit"',
        "dead_lettering_on_message_expiration    = true",
        "requires_duplicate_detection            = true",
    ):
        if token not in messaging:
            errors.append(f"messaging.tf missing contract/guardrail: {token}")

    identity = text("identity.tf")
    if identity.count('resource "azurerm_user_assigned_identity"') != 2:
        errors.append("identity.tf must define service for_each identity plus deployment identity")
    for token in (
        'resource "azurerm_federated_identity_credential" "deployment"',
        "https://token.actions.githubusercontent.com",
        'audience                  = ["api://AzureADTokenExchange"]',
        "Monitoring Metrics Publisher",
        "Azure Service Bus Data Sender",
        "Azure Service Bus Data Receiver",
        "Storage Blob Data Contributor",
        "principal_type                   = \"ServicePrincipal\"",
    ):
        if token not in identity:
            errors.append(f"identity.tf missing federated/scoped RBAC contract: {token}")
    if identity.count('resource "azurerm_role_assignment"') != 9:
        errors.append("identity.tf must define exactly 9 scoped role assignments")
    if re.search(r'role_definition_name\s*=\s*"(Owner|Contributor)"', identity):
        errors.append("identity.tf must not assign broad Owner/Contributor roles")
    for forbidden in ("client_secret", "administrator_password", "account_key"):
        if forbidden in identity:
            errors.append(f"identity.tf must not contain secret field: {forbidden}")

    observability = text("observability.tf")
    for token in (
        'resource "azurerm_log_analytics_workspace" "this"',
        'resource "azurerm_application_insights" "this"',
        'resource "azurerm_monitor_action_group" "this"',
        'resource "azurerm_monitor_diagnostic_setting" "postgres_logs"',
        'resource "azurerm_consumption_budget_resource_group" "this"',
        "daily_quota_gb               = var.log_daily_quota_gb",
        "daily_data_cap_in_gb                 = var.app_insights_daily_data_cap_gb",
        "local_authentication_enabled = false",
        "local_authentication_enabled         = false",
        "threshold      = 50",
        "threshold      = 80",
        "threshold      = 100",
        "start_date = var.budget_start_date",
    ):
        if token not in observability:
            errors.append(f"observability.tf missing bounded monitoring/budget contract: {token}")
    if observability.count('resource "azurerm_monitor_metric_alert"') != 3:
        errors.append("observability.tf must define exactly 3 metric alerts")

    outputs = text("outputs.tf")
    for token in (
        'output "private_networking_only"',
        'output "role_assignment_count"',
        'output "managed_identity_client_ids"',
        'output "application_insights_connection_string"',
        "sensitive   = true",
    ):
        if token not in outputs:
            errors.append(f"outputs.tf missing contract output: {token}")

    test_hcl = text("tests/azure_plan.tftest.hcl")
    if 'mock_provider "azurerm" {}' not in test_hcl:
        errors.append("azure_plan.tftest.hcl must use mock_provider")
    runs = re.findall(r'^run "([^"]+)"', test_hcl, re.M)
    if len(runs) < 13:
        errors.append(f"azure_plan.tftest.hcl has fewer than 13 runs: {len(runs)}")
    for token in (
        "expect_failures = [var.environment]",
        "expect_failures = [var.monthly_budget_usd]",
        "expect_failures = [var.budget_start_date]",
    ):
        if token not in test_hcl:
            errors.append(f"azure_plan.tftest.hcl missing negative guardrail: {token}")

    tfvars_example = text("terraform.tfvars.example")
    for token in ('environment                   = "azure-dev"', 'data_class                    = "synthetic"'):
        if token not in tfvars_example:
            errors.append(f"terraform.tfvars.example missing safe default: {token}")
    if "client_secret" in tfvars_example or "access_key" in tfvars_example:
        errors.append("terraform.tfvars.example must not contain secret fields")
    return errors


def validate_package_hygiene() -> list[str]:
    errors: list[str] = []
    for path in PACKAGE_ROOT.rglob("*"):
        if not path.is_file():
            continue
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if "__pycache__" in relative_parts or path.suffix in {".pyc", ".pyo"}:
            errors.append(f"Python cache residue in package: {path.relative_to(WORKSPACE_ROOT)}")
        if path.name.endswith((".tfstate", ".tfplan", ".sqlite")):
            errors.append(f"state/plan/db residue in package: {path.relative_to(WORKSPACE_ROOT)}")
        if path.name in {"backend.hcl", "terraform.tfvars"} or path.name.endswith(".tfstate"):
            errors.append(f"secret/state file in package: {path.relative_to(WORKSPACE_ROOT)}")
    for path in PACKAGE_ROOT.rglob("*.tfplan"):
        errors.append(f"plan residue in package: {path.relative_to(WORKSPACE_ROOT)}")
    return errors


def validate_fixture() -> list[str]:
    errors: list[str] = []
    if not FIXTURE_PATH.is_file():
        return [f"contract fixture missing: {FIXTURE_PATH}"]
    try:
        fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"fixture cannot be parsed: {error}"]
    if fixture.get("schema_version") != 1:
        errors.append("fixture schema_version must be 1")
    if fixture.get("reference") != "53" or fixture.get("provider") != "azure":
        errors.append("fixture must identify reference 53 and provider azure")
    if fixture.get("environment") != "azure-dev":
        errors.append("fixture environment must be azure-dev")
    status = fixture.get("status", {})
    expected_status = {
        "local_offline_validation": "IMPLEMENTED_AND_EXECUTED",
        "cloud_actions": "NOT EXECUTED",
        "cloud_verified": False,
        "feature_parity_claimed": False,
        "cross_cloud_equivalence_claimed": False,
        "zero_cost_claimed": False,
    }
    for key, expected in expected_status.items():
        if status.get(key) != expected:
            errors.append(f"fixture status.{key} must be {expected!r}")
    terraform = fixture.get("terraform", {})
    if terraform.get("root") != str(TF_RELATIVE):
        errors.append("fixture terraform.root must point to the azure-dev root")
    if terraform.get("provider_source") != "hashicorp/azurerm" or terraform.get("provider_version") != "5.16.0":
        errors.append("fixture must pin hashicorp/azurerm 5.16.0")
    if terraform.get("state_key") != "env/azure-dev/terraform.tfstate":
        errors.append("fixture state key must be env/azure-dev/terraform.tfstate")
    if terraform.get("use_azuread_auth") is not True or terraform.get("use_oidc") is not True:
        errors.append("fixture must require Azure AD auth and OIDC for backend")
    isolated_states = set(terraform.get("isolated_from_state_keys", []))
    if not {"env/aws-dev/terraform.tfstate", "env/gcp-dev/terraform.tfstate", "bootstrap/terraform.tfstate"} <= isolated_states:
        errors.append("fixture must record isolation from aws-dev, gcp-dev and bootstrap state")
    if terraform.get("state_key") in isolated_states:
        errors.append("fixture isolation list must not contain the azure-dev state key")
    if terraform.get("vnet_cidr") != "10.53.0.0/16":
        errors.append("fixture VNet CIDR must be 10.53.0.0/16")
    if not {"10.20.0.0/16", "10.52.0.0/16"} <= set(terraform.get("isolated_from_cidrs", [])):
        errors.append("fixture must record isolation from AWS and CDK lab CIDRs")

    capabilities = fixture.get("capabilities", {})
    expected_caps = {"storage", "messaging", "identity", "observability", "relational"}
    if set(capabilities) != expected_caps:
        errors.append(f"fixture capabilities must be exactly {sorted(expected_caps)}")
    for name, capability in capabilities.items():
        for field in ("aws_reference", "azure_candidate", "adapter"):
            if not capability.get(field):
                errors.append(f"fixture capability {name} missing {field}")
        if not capability.get("terraform_resources"):
            errors.append(f"fixture capability {name} missing terraform_resources")
        if len(capability.get("contract", [])) < 3:
            errors.append(f"fixture capability {name} needs at least 3 contract statements")
        non_eq = capability.get("non_equivalences", [])
        if len(non_eq) < 3:
            errors.append(f"fixture capability {name} needs at least 3 non_equivalences")
        if any("parity" in item.lower() and "not" not in item.lower() and "cannot" not in item.lower() and "differ" not in item.lower() for item in non_eq):
            errors.append(f"fixture capability {name} non_equivalences appears to overclaim parity")

    procedures = fixture.get("cloud_only_procedures", [])
    if len(procedures) < 6:
        errors.append("fixture must document at least 6 cloud-only procedures")
    procedure_ids = {item.get("id") for item in procedures}
    expected_ids = {
        "approval-gate",
        "terraform-backend-bootstrap",
        "terraform-init-plan",
        "terraform-apply",
        "runtime-contract-smoke",
        "teardown-residual",
    }
    if procedure_ids != expected_ids:
        errors.append(f"fixture cloud-only procedure ids mismatch: {sorted(procedure_ids)}")
    for procedure in procedures:
        if procedure.get("status") != "NOT EXECUTED":
            errors.append(f"fixture cloud procedure {procedure.get('id')} must be NOT EXECUTED")
        if not procedure.get("description"):
            errors.append(f"fixture cloud procedure {procedure.get('id')} missing description")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_53 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 53 |")
            and "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_53:
        errors.append("service map row 53 registry entry is missing")
    else:
        if "PLANNED" in row_53 or "NOT CREATED" in row_53:
            errors.append("service map row 53 still marks reference 53 as planned/not created")
        if "NOT EXECUTED" not in row_53 and "cloud" not in row_53.lower():
            errors.append("service map row 53 must preserve honest cloud status")
    row_52 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 52 |")
            and "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_52:
        errors.append("service map row 52 registry entry was modified or removed")
    if "| 51 |" not in map_text or "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md" not in map_text:
        errors.append("service map row 51 was modified or removed")
    if "| 51A |" not in map_text or "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md" not in map_text:
        errors.append("service map row 51A was modified or removed")
    if "reference **`54`**" not in map_text and "reference `54`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 54")
    map_width_errors = table_width_errors(map_text, "SERVICE_REFERENCE_MAP.md")
    if map_width_errors:
        errors.extend(map_width_errors[:10])
    else:
        print("Service map table-width check: 0 errors.")
    return errors


def main() -> int:
    errors: list[str] = []
    doc_errors, section_count, diagram_count = validate_doc()
    errors.extend(doc_errors)
    errors.extend(validate_terraform_root())
    errors.extend(validate_package_hygiene())
    errors.extend(validate_fixture())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 53 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, fixture honesty/non-equivalences, "
        "Terraform isolation/private/Entra/OIDC guardrails, no state/plan/cache residue, "
        "turn record at end, map row 53/rows 52/51/51A preserved and pointer 54."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
