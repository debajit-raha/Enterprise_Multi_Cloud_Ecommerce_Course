"""Load and statically validate reference 62 JSON contracts and templates.

These checks compare the package plans with repository contracts, reference 61
catalog data and provider-template text. They never call a cloud API and never
treat any plan as executed.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .paths import CONTRACTS_ROOT, PACKAGE_ROOT, STREAMING_LAB_ROOT

EXPECTED_TOPICS = 11
EXPECTED_PRIMARY_TOPICS = 7
EXPECTED_DLQ_TOPICS = 3
EXPECTED_EXTENSION_TOPICS = 4
EXPECTED_SUBJECTS = 21
EXPECTED_SERVICE_ACCOUNTS = 9
EXPECTED_ACLS = 63
EXPECTED_APPROVAL_FIELDS = 16
EXPECTED_TEARDOWN_ORDER = [
    "connectors-optional",
    "kafka-topics",
    "schema-subjects",
    "kafka-acls",
    "service-accounts",
    "network-dns-attachments",
    "kafka-cluster",
    "environment",
    "residual-check",
]
ALLOWED_RESOURCE_TYPES = {"TOPIC", "GROUP", "CLUSTER", "TRANSACTIONAL_ID", "DELEGATION_TOKEN"}
ALLOWED_OPERATIONS = {
    "READ", "WRITE", "CREATE", "DELETE", "ALTER", "DESCRIBE",
    "DESCRIBE_CONFIGS", "ALTER_CONFIGS", "IDEMPOTENT_WRITE",
}
FORBIDDEN_BROAD_OPERATIONS = {"ALL"}
REQUIRED_GAP_PREFIX = "GAP-"


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


@dataclass(frozen=True)
class LabConfig:
    contract: dict[str, Any]
    topic_plan: dict[str, Any]
    identity_plan: dict[str, Any]
    schema_gate: dict[str, Any]
    network_plan: dict[str, Any]
    teardown_plan: dict[str, Any]
    connector_plan: dict[str, Any]
    checklist: dict[str, Any]
    subjects_contract: dict[str, Any]
    reference_catalog: dict[str, Any]


def load_config() -> LabConfig:
    config_dir = PACKAGE_ROOT / "config"
    return LabConfig(
        contract=load_json(config_dir / "cloud-lab-contract.json"),
        topic_plan=load_json(config_dir / "topic-plan.json"),
        identity_plan=load_json(config_dir / "identity-acl-plan.json"),
        schema_gate=load_json(config_dir / "schema-gate-cases.json"),
        network_plan=load_json(config_dir / "network-dns-plan.json"),
        teardown_plan=load_json(config_dir / "teardown-plan.json"),
        connector_plan=load_json(config_dir / "connector-plan.json"),
        checklist=load_json(config_dir / "checklist.json"),
        subjects_contract=load_json(CONTRACTS_ROOT / "subjects.json"),
        reference_catalog=load_json(STREAMING_LAB_ROOT / "config" / "topic-catalog.json"),
    )


def expected_acl_rows(service_accounts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Derive the least-privilege Kafka ACL rows implied by service accounts."""

    rows: list[dict[str, Any]] = []
    for account in service_accounts:
        key = account["key"]
        if account.get("produceTopics"):
            rows.append({
                "principalKey": key,
                "resourceType": "CLUSTER",
                "resourceName": "kafka-cluster",
                "patternType": "LITERAL",
                "operation": "IDEMPOTENT_WRITE",
                "permission": "ALLOW",
                "host": "*",
            })
        for topic in account.get("produceTopics", []):
            rows.append({
                "principalKey": key,
                "resourceType": "TOPIC",
                "resourceName": topic,
                "patternType": "LITERAL",
                "operation": "WRITE",
                "permission": "ALLOW",
                "host": "*",
            })
            rows.append({
                "principalKey": key,
                "resourceType": "TOPIC",
                "resourceName": topic,
                "patternType": "LITERAL",
                "operation": "DESCRIBE",
                "permission": "ALLOW",
                "host": "*",
            })
        for topic in account.get("consumeTopics", []):
            rows.append({
                "principalKey": key,
                "resourceType": "TOPIC",
                "resourceName": topic,
                "patternType": "LITERAL",
                "operation": "READ",
                "permission": "ALLOW",
                "host": "*",
            })
            rows.append({
                "principalKey": key,
                "resourceType": "TOPIC",
                "resourceName": topic,
                "patternType": "LITERAL",
                "operation": "DESCRIBE",
                "permission": "ALLOW",
                "host": "*",
            })
        for group in account.get("consumerGroups", []):
            rows.append({
                "principalKey": key,
                "resourceType": "GROUP",
                "resourceName": group["resourceName"],
                "patternType": group["patternType"],
                "operation": "READ",
                "permission": "ALLOW",
                "host": "*",
            })
    return rows


def _acl_key(row: dict[str, Any]) -> tuple[str, ...]:
    return (
        str(row.get("principalKey")),
        str(row.get("resourceType")),
        str(row.get("resourceName")),
        str(row.get("patternType")),
        str(row.get("operation")),
        str(row.get("permission")),
        str(row.get("host")),
    )


def validate_topics(config: LabConfig) -> list[str]:
    errors: list[str] = []
    topics = config.topic_plan.get("topics", [])
    if len(topics) != EXPECTED_TOPICS:
        errors.append(f"topic plan must declare {EXPECTED_TOPICS} topics, found {len(topics)}")
    kinds = [topic.get("kind") for topic in topics]
    if kinds.count("dlq") != EXPECTED_DLQ_TOPICS:
        errors.append(f"topic plan must declare {EXPECTED_DLQ_TOPICS} DLQ topics")
    if kinds.count("event") != EXPECTED_TOPICS - EXPECTED_DLQ_TOPICS:
        errors.append("topic plan event-topic count mismatch")
    names = [topic.get("name") for topic in topics]
    if len(set(names)) != len(names):
        errors.append("topic plan contains duplicate names")
    primary = [
        "ecom.catalog.v1", "ecom.inventory.v1", "ecom.orders.v1",
        "ecom.payments.v1", "ecom.invoices.v1", "ecom.notifications.v1",
        "ecom.analytics.v1",
    ]
    missing_primary = [name for name in primary if name not in names]
    if missing_primary:
        errors.append(f"topic plan missing primary topics: {missing_primary}")

    ref_topics = {topic["name"]: topic for topic in config.reference_catalog.get("topics", [])}
    for topic in topics:
        name = topic.get("name", "")
        if not re.fullmatch(r"ecom(?:\.[a-z0-9_]+)+\.v1", name):
            errors.append(f"topic name violates repository convention: {name}")
        if name not in ref_topics:
            errors.append(f"topic absent from reference 61 catalog: {name}")
            continue
        reference = ref_topics[name]
        for field in ("kind", "partitions", "retentionMs"):
            if topic.get(field) != reference.get(field):
                errors.append(f"topic {name} {field} differs from reference 61 catalog")
        if topic.get("cloudConfig", {}).get("cleanup.policy") != "delete":
            errors.append(f"topic {name} must use cleanup.policy=delete")
        if topic.get("cloudConfig", {}).get("retention.ms") != str(topic.get("retentionMs")):
            errors.append(f"topic {name} cloudConfig retention.ms mismatch")
        if topic.get("cloudConfig", {}).get("min.insync.replicas") is not None:
            errors.append(f"topic {name} must not set min.insync.replicas statically")
        subjects = set(topic.get("schemaSubjects", []))
        expected_subjects = set(reference.get("schemaSubjects", []))
        if subjects != expected_subjects:
            errors.append(f"topic {name} schemaSubjects differ from reference 61 catalog")
        if topic.get("producers") != reference.get("producers"):
            errors.append(f"topic {name} producers differ from reference 61 catalog")
        expected_consumers = [
            consumer
            for consumer in reference.get("consumers", [])
            if consumer != "operator-replay"
        ]
        if topic.get("consumers") != expected_consumers:
            errors.append(f"topic {name} consumers differ from reference 61 catalog (excluding approval-gated operator-replay)")
        if topic.get("dlqTopic") != reference.get("dlqTopic"):
            errors.append(f"topic {name} dlqTopic differs from reference 61 catalog")

    planned_subjects = {
        subject for topic in topics for subject in topic.get("schemaSubjects", [])
    }
    contract_subjects = {
        entry["subject"] for entry in config.subjects_contract.get("subjects", [])
    }
    if len(contract_subjects) != EXPECTED_SUBJECTS:
        errors.append(
            f"contracts/subjects.json must declare {EXPECTED_SUBJECTS} subjects, found {len(contract_subjects)}"
        )
    if planned_subjects != contract_subjects:
        errors.append("topic plan schema subjects differ from contracts/subjects.json")
    return errors


def validate_schema_gate(config: LabConfig) -> list[str]:
    errors: list[str] = []
    gate = config.schema_gate
    if gate.get("cloudActions") != "NOT EXECUTED":
        errors.append("schema gate cloudActions must be NOT EXECUTED")
    if gate.get("compatibility") != "BACKWARD_TRANSITIVE":
        errors.append("schema gate compatibility must be BACKWARD_TRANSITIVE")
    if gate.get("subjectCount") != EXPECTED_SUBJECTS:
        errors.append("schema gate subjectCount must be 21")
    if gate.get("softDeleteDefault") is not True:
        errors.append("schema gate softDeleteDefault must be true")
    if gate.get("hardDeleteRequiresApproval") is not True:
        errors.append("schema gate hardDeleteRequiresApproval must be true")
    cases = gate.get("cases", [])
    if len(cases) != 8:
        errors.append("schema gate must define 8 evolution cases")
    compatible = [case for case in cases if case.get("expected") == "COMPATIBLE"]
    breaking = [case for case in cases if case.get("expected") == "BREAKING"]
    if len(compatible) != 3 or len(breaking) != 5:
        errors.append("schema gate must expect 3 compatible and 5 breaking cases")
    if len({case.get("name") for case in cases}) != len(cases):
        errors.append("schema gate case names must be unique")
    if gate.get("evolutionPolicy", {}).get("compatibility") != "BACKWARD_TRANSITIVE":
        errors.append("schema evolution policy must be BACKWARD_TRANSITIVE")
    notes = str(gate.get("notes", []))
    if "NOT EXECUTED" not in notes:
        errors.append("schema gate notes must disclose NOT EXECUTED")
    for subject in config.subjects_contract.get("subjects", []):
        schema_path = CONTRACTS_ROOT / subject.get("schemaFile", "")
        if not schema_path.is_file():
            errors.append(f"missing repository schema file: {subject.get('schemaFile')}")
        if subject.get("compatibility") != "BACKWARD_TRANSITIVE":
            errors.append(f"subject {subject.get('subject')} contract compatibility mismatch")
    return errors


def validate_identity(config: LabConfig) -> list[str]:
    errors: list[str] = []
    plan = config.identity_plan
    if plan.get("cloudActions") != "NOT EXECUTED":
        errors.append("identity plan cloudActions must be NOT EXECUTED")
    if plan.get("denyByDefault") is not True:
        errors.append("identity plan must deny by default")
    if plan.get("wildcardTopicAcls") is not False:
        errors.append("identity plan must forbid wildcard topic ACLs")
    accounts = plan.get("serviceAccounts", [])
    if len(accounts) != EXPECTED_SERVICE_ACCOUNTS:
        errors.append(
            f"identity plan must declare {EXPECTED_SERVICE_ACCOUNTS} service accounts, found {len(accounts)}"
        )
    keys = [account.get("key") for account in accounts]
    if len(set(keys)) != len(keys):
        errors.append("service account keys must be unique")
    for account in accounts:
        if account.get("apiKeysCreatedByTerraform") is not False:
            errors.append(f"service account {account.get('key')} must not create API keys in Terraform")
        if "NOT EXECUTED" not in str(account.get("status", "")):
            errors.append(f"service account {account.get('key')} status must be NOT EXECUTED")
        if "Vault" not in str(account.get("credentialSource", "")):
            errors.append(f"service account {account.get('key')} must reference Vault/secret manager credential source")
        for topic in account.get("produceTopics", []) + account.get("consumeTopics", []):
            if topic not in {t["name"] for t in config.topic_plan.get("topics", [])}:
                errors.append(f"service account {account.get('key')} references unknown topic {topic}")
        for group in account.get("consumerGroups", []):
            if group.get("patternType") not in {"LITERAL", "PREFIXED"}:
                errors.append(f"service account {account.get('key')} has invalid group pattern")
            if group.get("patternType") == "PREFIXED" and account.get("key") != "analytics-service":
                errors.append("only analytics-service may use a PREFIXED consumer group in this lab")
            if not str(group.get("resourceName", "")):
                errors.append(f"service account {account.get('key')} has empty consumer group")
        if account.get("key") == "analytics-service":
            groups = account.get("consumerGroups", [])
            if len(groups) != 1 or groups[0].get("patternType") != "PREFIXED":
                errors.append("analytics-service must use one PREFIXED analytics-projection group")
        else:
            for group in account.get("consumerGroups", []):
                if group.get("patternType") != "LITERAL":
                    errors.append(f"service account {account.get('key')} group must be LITERAL")

    acls = plan.get("acls", [])
    if len(acls) != EXPECTED_ACLS:
        errors.append(f"identity plan must declare {EXPECTED_ACLS} ACL rows, found {len(acls)}")
    expected = expected_acl_rows(accounts)
    actual_keys = [_acl_key(row) for row in acls]
    if len(set(actual_keys)) != len(actual_keys):
        errors.append("identity plan contains duplicate ACL rows")
    expected_keys = {_acl_key(row) for row in expected}
    if set(actual_keys) != expected_keys:
        missing = sorted(expected_keys - set(actual_keys))
        extra = sorted(set(actual_keys) - expected_keys)
        errors.append(f"ACL rows do not match least-privilege derivation; missing={missing[:3]} extra={extra[:3]}")
    for row in acls:
        if row.get("permission") != "ALLOW":
            errors.append("all reference 62 ACL rows must be explicit ALLOW")
        if row.get("resourceType") not in ALLOWED_RESOURCE_TYPES:
            errors.append(f"unsupported ACL resource type: {row.get('resourceType')}")
        if row.get("operation") in FORBIDDEN_BROAD_OPERATIONS or row.get("operation") not in ALLOWED_OPERATIONS:
            errors.append(f"broad or unknown ACL operation: {row.get('operation')}")
        if row.get("patternType") not in {"LITERAL", "PREFIXED"}:
            errors.append(f"invalid ACL pattern type: {row.get('patternType')}")
        if row.get("resourceType") == "TOPIC" and (row.get("resourceName") in {"*", ""} or row.get("patternType") == "PREFIXED"):
            errors.append("wildcard/prefix TOPIC ACL is forbidden")
        if row.get("resourceType") == "CLUSTER" and row.get("operation") != "IDEMPOTENT_WRITE":
            errors.append("cluster ACL restricted to IDEMPOTENT_WRITE in reference 62")
        if row.get("resourceType") == "GROUP" and row.get("patternType") == "PREFIXED" and row.get("resourceName") != "analytics-projection":
            errors.append("only analytics-projection group prefix is allowed")
        principal = row.get("principalKey")
        if principal not in set(keys):
            errors.append(f"ACL row references unknown service account key: {principal}")

    for account in accounts:
        produced = set(account.get("produceTopics", []))
        consumed = set(account.get("consumeTopics", []))
        for access in account.get("schemaAccess", []):
            subject = access.get("subject", "")
            access_kind = access.get("access")
            if access_kind not in {"read", "write"}:
                errors.append(f"unsupported schema access kind: {access_kind}")
            topic = subject.split("-", 1)[0]
            if access_kind == "write" and topic not in produced:
                errors.append(f"{account.get('key')} writes schema subject outside produced topic: {subject}")
            if access_kind == "read" and topic not in consumed:
                errors.append(f"{account.get('key')} reads schema subject outside consumed topic: {subject}")
    return errors


def validate_network_and_connectors(config: LabConfig) -> list[str]:
    errors: list[str] = []
    contract = config.contract
    network = config.network_plan
    if contract.get("privateNetwork", {}).get("defaultMode") != "disabled":
        errors.append("contract private network default must be disabled")
    if network.get("defaultMode") != "disabled" or network.get("cloudActions") != "NOT EXECUTED":
        errors.append("network plan must default to disabled with NOT EXECUTED status")
    if set(network.get("modes", {})) != {"disabled", "privatelink", "peering"}:
        errors.append("network plan modes must be disabled, privatelink and peering")
    if network.get("dnsVerification", {}).get("status") != "NOT EXECUTED":
        errors.append("DNS verification must be NOT EXECUTED")
    if network.get("modes", {}).get("peering", {}).get("supportedCloudsInCurrentTemplate") != ["AWS"]:
        errors.append("peering template cloud limitation must be recorded as AWS only")
    if not network.get("residualChecks"):
        errors.append("network plan needs residual checks")
    connectors = contract.get("connectors", {})
    if connectors.get("optional") is not True or connectors.get("enabledByDefault") is not False:
        errors.append("connectors must be optional and disabled by default")
    if connectors.get("status") != "NOT EXECUTED":
        errors.append("connectors status must be NOT EXECUTED")
    connector_plan = config.connector_plan
    if connector_plan.get("optional") is not True or connector_plan.get("defaultEnabled") is not False:
        errors.append("connector plan must be optional and disabled by default")
    if connector_plan.get("terraformResourcesIncluded") != []:
        errors.append("connector plan must include no connector Terraform resources by default")
    if connector_plan.get("status") != "NOT EXECUTED":
        errors.append("connector plan status must be NOT EXECUTED")
    return errors


def validate_teardown(config: LabConfig) -> list[str]:
    errors: list[str] = []
    contract_order = config.contract.get("teardownOrder", [])
    if contract_order != EXPECTED_TEARDOWN_ORDER:
        errors.append("contract teardown order mismatch")
    plan_order = [step.get("id") for step in config.teardown_plan.get("order", [])]
    if plan_order != EXPECTED_TEARDOWN_ORDER:
        errors.append("teardown plan order mismatch")
    if config.teardown_plan.get("cloudActions") != "NOT EXECUTED":
        errors.append("teardown plan cloudActions must be NOT EXECUTED")
    if config.teardown_plan.get("connectorsOptional") is not True:
        errors.append("teardown plan must mark connectors optional")
    if config.teardown_plan.get("billingLagPossible") is not True:
        errors.append("teardown plan must acknowledge billing lag")
    if config.teardown_plan.get("zeroCostClaimed") is not False:
        errors.append("teardown plan must not claim zero cost")
    steps = config.teardown_plan.get("order", [])
    if [step.get("step") for step in steps] != list(range(1, len(steps) + 1)):
        errors.append("teardown step numbering must be contiguous from 1")
    for step in steps:
        if step.get("status") != "NOT EXECUTED":
            errors.append(f"teardown step {step.get('id')} status must be NOT EXECUTED")
        if not step.get("teardownAction") or not step.get("operatorCheck"):
            errors.append(f"teardown step {step.get('id')} needs action and operator check")
    if len(config.teardown_plan.get("residualChecklist", [])) < 8:
        errors.append("teardown residual checklist too short")
    return errors


def validate_contract_metadata(config: LabConfig) -> list[str]:
    errors: list[str] = []
    contract = config.contract
    if contract.get("reference") != "62":
        errors.append("contract reference must be 62")
    if contract.get("cloudActions") != "NOT EXECUTED":
        errors.append("contract cloudActions must be NOT EXECUTED")
    if contract.get("localValidationOnly") is not True:
        errors.append("contract localValidationOnly must be true")
    status = str(contract.get("status", ""))
    if "CLOUD_NOT_EXECUTED" not in status:
        errors.append("contract status must disclose cloud NOT EXECUTED")
    provider = contract.get("provider", {})
    if provider.get("source") != "confluentinc/confluent" or provider.get("pinnedVersion") != "2.97.0":
        errors.append("provider pin must be confluentinc/confluent = 2.97.0")
    for field in ("initExecuted", "validateExecuted", "planExecuted", "applyExecuted", "destroyExecuted"):
        if provider.get(field) is not False:
            errors.append(f"provider flag {field} must be false")
    gate = contract.get("approvalGate", {})
    if len(gate.get("requiredFields", [])) != EXPECTED_APPROVAL_FIELDS:
        errors.append(f"approval gate must require {EXPECTED_APPROVAL_FIELDS} fields")
    if gate.get("status") != "NOT EXECUTED":
        errors.append("approval gate status must be NOT EXECUTED")
    for tier in contract.get("tierVerification", []):
        for field in ("officialDocsVerified", "regionAvailabilityVerified", "pricingVerified"):
            if tier.get(field) is not False:
                errors.append(f"tier {tier.get('tier')} flag {field} must be false")
        if tier.get("status") != "NOT EXECUTED":
            errors.append(f"tier {tier.get('tier')} status must be NOT EXECUTED")
    docs = contract.get("officialDocsVerification", {})
    if docs.get("status") != "NOT EXECUTED" or docs.get("priceQuotesStored") is not False:
        errors.append("official docs verification must be NOT EXECUTED with no price quotes")
    for claim in ("slaClaimed", "featureParityClaimed", "zoneAvailabilityClaimed"):
        if docs.get(claim) is not False:
            errors.append(f"official docs flag {claim} must be false")
    secret = contract.get("secretBoundary", {})
    if secret.get("vaultReference") != "43" or secret.get("outputsContainSecrets") is not False:
        errors.append("secret boundary must reference Vault 43 and no secret outputs")
    boundaries = contract.get("sequencing", {}).get("boundaries", {})
    if boundaries.get("ecsFargatePrimary") is not True or boundaries.get("vaultRole") != "only secret manager":
        errors.append("sequencing boundaries changed")
    if boundaries.get("packerRole") != "EC2 AMIs only, never Fargate images":
        errors.append("Packer boundary changed")
    gaps = contract.get("recordedGaps", [])
    if len(gaps) < 9:
        errors.append("recorded gap register too short")
    gap_ids = [gap.get("id", "") for gap in gaps]
    if len(set(gap_ids)) != len(gap_ids):
        errors.append("recorded gap ids must be unique")
    for gap in gaps:
        if not gap.get("id", "").startswith(REQUIRED_GAP_PREFIX):
            errors.append(f"gap id must start with {REQUIRED_GAP_PREFIX}: {gap.get('id')}")
        if "NOT" not in str(gap.get("status")) and "RECORDED" not in str(gap.get("status")):
            errors.append(f"gap {gap.get('id')} status must be honest")
    items = [
        item for area in config.checklist.get("areas", []) for item in area.get("items", [])
    ]
    if len(items) != 18:
        errors.append(f"checklist must contain 18 items, found {len(items)}")
    if config.checklist.get("cloudActions") != "NOT EXECUTED":
        errors.append("checklist cloudActions must be NOT EXECUTED")
    for item in items:
        if not str(item.get("cloudEvidence", "")).startswith("NOT EXECUTED"):
            errors.append(f"checklist item {item.get('id')} cloud evidence must start with NOT EXECUTED")
    return errors


def validate_configs(config: LabConfig | None = None) -> list[str]:
    config = config or load_config()
    errors: list[str] = []
    errors.extend(validate_contract_metadata(config))
    errors.extend(validate_topics(config))
    errors.extend(validate_schema_gate(config))
    errors.extend(validate_identity(config))
    errors.extend(validate_network_and_connectors(config))
    errors.extend(validate_teardown(config))
    return errors
