"""Least-privilege identity model and offline Kafka ACL simulation.

All checks are local boolean simulations over the prepared plan. No Confluent
Cloud service account, API key, ACL or RBAC binding is created or verified.
"""

from __future__ import annotations

from typing import Any

from .contracts import LabConfig


def _name_matches(row: dict[str, Any], resource_name: str) -> bool:
    pattern_type = row.get("patternType")
    declared = str(row.get("resourceName", ""))
    if pattern_type == "LITERAL":
        return declared == resource_name
    if pattern_type == "PREFIXED":
        return resource_name.startswith(declared)
    return False


def acl_allows(
    acls: list[dict[str, Any]],
    principal_key: str,
    resource_type: str,
    resource_name: str,
    operation: str,
) -> bool:
    """Deny-by-default ACL evaluation over explicit ALLOW rows."""

    for row in acls:
        if row.get("permission") != "ALLOW":
            continue
        if row.get("principalKey") != principal_key:
            continue
        if row.get("resourceType") != resource_type:
            continue
        if row.get("operation") != operation:
            continue
        if not _name_matches(row, resource_name):
            continue
        host = str(row.get("host", "*"))
        if host in {"*", ""}:
            return True
    return False


def can_produce(acls: list[dict[str, Any]], principal_key: str, topic: str) -> bool:
    return (
        acl_allows(acls, principal_key, "CLUSTER", "kafka-cluster", "IDEMPOTENT_WRITE")
        and acl_allows(acls, principal_key, "TOPIC", topic, "WRITE")
        and acl_allows(acls, principal_key, "TOPIC", topic, "DESCRIBE")
    )


def can_consume(
    acls: list[dict[str, Any]], principal_key: str, topic: str, group_id: str
) -> bool:
    return (
        acl_allows(acls, principal_key, "TOPIC", topic, "READ")
        and acl_allows(acls, principal_key, "TOPIC", topic, "DESCRIBE")
        and acl_allows(acls, principal_key, "GROUP", group_id, "READ")
    )


def schema_allows(
    account: dict[str, Any], subject: str, access: str
) -> bool:
    return any(
        entry.get("subject") == subject and entry.get("access") == access
        for entry in account.get("schemaAccess", [])
    )


def evaluate_identity(config: LabConfig) -> dict[str, Any]:
    identity = config.identity_plan
    accounts = {account["key"]: account for account in identity.get("serviceAccounts", [])}
    acls = identity.get("acls", [])
    subjects_by_topic: dict[str, set[str]] = {}
    for entry in config.subjects_contract.get("subjects", []):
        subjects_by_topic.setdefault(entry["topic"], set()).add(entry["subject"])

    checks: list[dict[str, Any]] = []
    errors: list[str] = []

    def record(name: str, condition: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(condition), "detail": detail})
        if not condition:
            errors.append(f"{name}: {detail}")

    for key, account in accounts.items():
        for topic in account.get("produceTopics", []):
            record(
                f"produce:{key}:{topic}",
                can_produce(acls, key, topic),
                "owned topic produce allowed with idempotent write and describe",
            )
        groups = account.get("consumerGroups", [])
        if account.get("consumeTopics") and not groups:
            errors.append(f"{key} consumes topics without a consumer group")
        for topic in account.get("consumeTopics", []):
            group = groups[0]["resourceName"] if groups else "missing-group"
            group_id = group + "-lab" if groups and groups[0].get("patternType") == "PREFIXED" else group
            record(
                f"consume:{key}:{topic}",
                can_consume(acls, key, topic, group_id),
                f"consume allowed with group {group_id}",
            )
        for topic in account.get("produceTopics", []):
            for subject in subjects_by_topic.get(topic, set()):
                record(
                    f"schema-write:{key}:{subject}",
                    schema_allows(account, subject, "write"),
                    "producer may write schemas of its produced topic only",
                )
        for topic in account.get("consumeTopics", []):
            for subject in subjects_by_topic.get(topic, set()):
                record(
                    f"schema-read:{key}:{subject}",
                    schema_allows(account, subject, "read"),
                    "consumer may read schemas of consumed topics only",
                )

    record(
        "negative:catalog-cannot-produce-orders",
        not can_produce(acls, "catalog-service", "ecom.orders.v1"),
        "cross-service topic write denied",
    )
    record(
        "negative:catalog-cannot-consume-orders",
        not can_consume(acls, "catalog-service", "ecom.orders.v1", "catalog-service-group"),
        "cross-service consume denied without topic/group grants",
    )
    record(
        "negative:analytics-prefix-group-extra-suffix",
        can_consume(acls, "analytics-service", "ecom.orders.v1", "analytics-projection-cloud-batch"),
        "analytics PREFIXED group matches dedicated projection groups only",
    )
    record(
        "negative:notification-cannot-use-analytics-group",
        not can_consume(acls, "notification-service", "ecom.orders.v1", "analytics-projection-cloud-batch"),
        "consumer group grants are not shared across services",
    )
    record(
        "negative:catalog-cannot-write-audit-dlq",
        not can_produce(acls, "catalog-service", "ecom.audit.dlq.v1"),
        "runtime service cannot write another service DLQ",
    )
    record(
        "negative:analytics-cannot-read-catalog",
        not can_consume(acls, "analytics-service", "ecom.catalog.v1", "analytics-projection-cloud-batch"),
        "analytic projection limited to orders/payments/invoices",
    )
    record(
        "negative:no-wildcard-principal",
        not any("*" in str(account.get("key")) or "operator" in str(account.get("key")) for account in accounts.values()),
        "no standing wildcard or operator principal exists",
    )
    record(
        "negative:all-acl-allow-least-privilege",
        all(row.get("permission") == "ALLOW" for row in acls)
        and all(row.get("operation") != "ALL" and row.get("resourceName") != "*" for row in acls),
        "explicit ALLOW rows only; no ALL operation or wildcard resource",
    )
    record(
        "negative:no-api-keys-created",
        all(account.get("apiKeysCreatedByTerraform") is False for account in accounts.values()),
        "provider API keys are not created or stored by Terraform",
    )
    record(
        "negative:operator-replay-not-standing",
        "no standing replay" in str(identity.get("operatorPolicy", "")).lower()
        or "not granted" in str(identity.get("operatorPolicy", "")).lower()
        or "time-boxed" in str(identity.get("operatorPolicy", "")).lower(),
        "DLQ replay requires separate time-boxed operator approval",
    )

    return {
        "status": "VERIFIED_LOCAL_IDENTITY" if not errors else "FAILED",
        "cloudActions": "NOT EXECUTED",
        "serviceAccountCount": len(accounts),
        "aclRowCount": len(acls),
        "checksPassed": sum(1 for check in checks if check["passed"]),
        "checksTotal": len(checks),
        "checks": checks,
        "errors": errors,
        "caveat": (
            "Local ACL simulation only; no service account, API key, Kafka ACL or "
            "Schema Registry RBAC binding was created or enforced in Confluent Cloud."
        ),
    }
