"""Static audit of the pinned Terraform templates and teardown ordering.

This module reads Terraform text only. It does not download providers, run
terraform init/validate/plan/apply/destroy or call any cloud API.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from .contracts import EXPECTED_TEARDOWN_ORDER
from .paths import PACKAGE_ROOT

BOOTSTRAP_RESOURCES = {
    "confluent_environment",
    "confluent_kafka_cluster",
    "confluent_network",
    "confluent_private_link_attachment",
    "confluent_peering",
}
CONTROLPLANE_RESOURCES = {
    "confluent_kafka_topic",
    "confluent_subject_config",
    "confluent_schema",
    "confluent_service_account",
    "confluent_kafka_acl",
}
FORBIDDEN_RESOURCE_TYPES = {
    "confluent_api_key",
    "confluent_connector",
    "confluent_service_account_api_key",
}


def terraform_files() -> list[Path]:
    return sorted((PACKAGE_ROOT / "terraform").rglob("*.tf"))


def _strip_comment(line: str) -> str:
    stripped = line.lstrip()
    if stripped.startswith("#"):
        return ""
    return line.split("#", 1)[0]


def _resource_types(text: str) -> list[str]:
    found: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("resource "):
            parts = stripped.split('"')
            if len(parts) >= 4:
                found.append(f"{parts[1]}.{parts[3]}")
    return found


def _balanced_braces(text: str) -> bool:
    depth = 0
    for line in text.splitlines():
        cleaned = _strip_comment(line)
        depth += cleaned.count("{") - cleaned.count("}")
        if depth < 0:
            return False
    return depth == 0


def static_terraform_errors() -> list[str]:
    errors: list[str] = []
    files = terraform_files()
    if len(files) != 7:
        errors.append(f"expected 7 Terraform files, found {len(files)}")
    by_rel = {str(path.relative_to(PACKAGE_ROOT)): path.read_text(encoding="utf-8") for path in files}
    all_text = "\n".join(by_rel.values())

    for rel, text in by_rel.items():
        if not _balanced_braces(text):
            errors.append(f"unbalanced braces in {rel}")
        if "\t" in text:
            errors.append(f"tab character in {rel}")
        if 'backend "' in text or "backend \"" in text:
            errors.append(f"remote backend must not be committed in {rel}")
        if "credentials {" in text or "credentials{" in text:
            errors.append(f"inline provider credentials block forbidden in {rel}")
        if "confluent_api_key" in text:
            errors.append(f"provider API key resource forbidden in {rel}")
        if "confluent_connector" in text:
            errors.append(f"connector is optional and disabled by default; resource found in {rel}")
        if "local_file" in text or "null_resource" in text:
            errors.append(f"unexpected local/null resource in {rel}")

    bootstrap_text = "\n".join(text for rel, text in by_rel.items() if rel.startswith("terraform/bootstrap/"))
    controlplane_text = "\n".join(text for rel, text in by_rel.items() if rel.startswith("terraform/controlplane/"))

    for label, text in (("bootstrap", bootstrap_text), ("controlplane", controlplane_text)):
        if 'source  = "confluentinc/confluent"' not in text:
            errors.append(f"{label} versions.tf must pin confluentinc/confluent")
        if 'version = "= 2.97.0"' not in text:
            errors.append(f"{label} versions.tf must pin provider version = 2.97.0")
        if 'required_version = ">= 1.6.0"' not in text:
            errors.append(f"{label} versions.tf must require Terraform >= 1.6.0")
        if 'provider "confluent" {}' not in text:
            errors.append(f"{label} provider must be configured only via injected environment")

    bootstrap_resources = {item.split(".", 1)[0] for item in _resource_types(bootstrap_text)}
    controlplane_resources = {item.split(".", 1)[0] for item in _resource_types(controlplane_text)}
    if bootstrap_resources != BOOTSTRAP_RESOURCES:
        errors.append(f"bootstrap resources differ from contract: {sorted(bootstrap_resources)}")
    if controlplane_resources != CONTROLPLANE_RESOURCES:
        errors.append(f"controlplane resources differ from contract: {sorted(controlplane_resources)}")
    if bootstrap_resources & controlplane_resources:
        errors.append("bootstrap and controlplane roots must not duplicate resource types")
    forbidden_found = (bootstrap_resources | controlplane_resources) & FORBIDDEN_RESOURCE_TYPES
    if forbidden_found:
        errors.append(f"forbidden default cloud resources declared: {sorted(forbidden_found)}")

    required_bootstrap_snippets = [
        'resource "confluent_environment" "lab"',
        'package = var.stream_governance_package',
        'resource "confluent_kafka_cluster" "primary"',
        'dynamic "basic"',
        'dynamic "standard"',
        'dynamic "dedicated"',
        'cku = var.dedicated_cku',
        'dynamic "enterprise"',
        'resource "confluent_network" "private"',
        'count = local.private_network_any ? 1 : 0',
        'connection_types = local.private_link_enabled ? ["PRIVATELINK"] : ["PEERING"]',
        'resource "confluent_private_link_attachment" "lab"',
        'count = local.private_link_enabled ? 1 : 0',
        'resource "confluent_peering" "lab"',
        'count = local.peering_enabled ? 1 : 0',
        'var.cloud == "AWS"',
        'prevent_destroy = false',
    ]
    for snippet in required_bootstrap_snippets:
        if snippet not in bootstrap_text:
            errors.append(f"bootstrap template missing required snippet: {snippet}")

    required_controlplane_snippets = [
        'resource "confluent_kafka_topic" "catalog"',
        'for_each = local.topics',
        'config           = each.value.cloudConfig',
        'resource "confluent_subject_config" "compatibility"',
        'compatibility_level = "BACKWARD_TRANSITIVE"',
        'resource "confluent_schema" "event"',
        'file("${path.module}/../../../../contracts/${each.value.schemaFile}")',
        'depends_on = [confluent_subject_config.compatibility]',
        'resource "confluent_service_account" "runtime"',
        'resource "confluent_kafka_acl" "runtime"',
        'principal     = "User:${confluent_service_account.runtime[each.value.principalKey].id}"',
        'permission    = each.value.permission',
        'for_each = local.acl_rows',
    ]
    for snippet in required_controlplane_snippets:
        if snippet not in controlplane_text:
            errors.append(f"controlplane template missing required snippet: {snippet}")

    variables_text = by_rel.get("terraform/bootstrap/variables.tf", "")
    if 'default     = false' not in variables_text or 'variable "enable_private_networking"' not in variables_text:
        errors.append("private networking variable must default to false")
    if 'default     = "disabled"' not in variables_text or 'variable "private_network_mode"' not in variables_text:
        errors.append("private network mode variable must default to disabled")
    for variable in (
        "environment_name", "cluster_name", "cloud", "region", "cluster_tier",
        "availability", "dedicated_cku", "stream_governance_package",
        "enable_private_networking", "private_network_mode",
        "private_network_zones", "private_network_cidr",
        "peering_customer_account", "peering_customer_vpc",
        "peering_customer_routes", "peering_customer_region",
    ):
        if f'variable "{variable}"' not in variables_text:
            errors.append(f"bootstrap variable missing: {variable}")

    outputs_text = "\n".join(
        text for rel, text in by_rel.items() if rel.endswith("outputs.tf")
    )
    for forbidden_word in ("secret", "password", "api_key", "credential"):
        if forbidden_word in outputs_text.lower():
            errors.append(f"outputs must not mention or expose {forbidden_word}")
    for output in (
        "environment_id", "cluster_id", "cluster_rest_endpoint",
        "private_network_id", "private_link_attachment_id", "peering_id",
        "topic_names", "subject_names", "service_account_count", "acl_count",
    ):
        if f'output "{output}"' not in outputs_text:
            errors.append(f"expected output missing: {output}")

    for forbidden in ("lkc-", "AKIA", "ASIA", "-----BEGIN", "hvs."):
        if forbidden in all_text:
            errors.append(f"Terraform templates contain forbidden credential-like literal: {forbidden}")

    errors.extend(teardown_order_errors(EXPECTED_TEARDOWN_ORDER))
    return errors


def teardown_order_errors(order: Iterable[str]) -> list[str]:
    steps = list(order)
    errors: list[str] = []
    if steps != EXPECTED_TEARDOWN_ORDER:
        errors.append("teardown order does not match approved dependency order")
    position = {step: index for index, step in enumerate(steps)}
    required_before = [
        ("connectors-optional", "kafka-topics"),
        ("kafka-topics", "schema-subjects"),
        ("schema-subjects", "kafka-acls"),
        ("kafka-acls", "service-accounts"),
        ("service-accounts", "kafka-cluster"),
        ("network-dns-attachments", "kafka-cluster"),
        ("kafka-cluster", "environment"),
        ("environment", "residual-check"),
    ]
    for earlier, later in required_before:
        if earlier not in position or later not in position:
            errors.append(f"teardown order missing {earlier} or {later}")
        elif position[earlier] > position[later]:
            errors.append(f"teardown inversion: {earlier} must precede {later}")
    if steps and steps[-1] != "residual-check":
        errors.append("residual-check must be the final teardown step")
    missing = [step for step in EXPECTED_TEARDOWN_ORDER if step not in steps]
    extra = [step for step in steps if step not in EXPECTED_TEARDOWN_ORDER]
    if missing:
        errors.append(f"teardown order missing steps: {missing}")
    if extra:
        errors.append(f"teardown order has unexpected steps: {extra}")
    return errors
