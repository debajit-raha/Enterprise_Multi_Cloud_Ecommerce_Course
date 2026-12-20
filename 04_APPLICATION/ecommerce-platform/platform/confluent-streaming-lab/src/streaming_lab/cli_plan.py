"""Generates local and approval-gated Confluent/Kafka command plans.

No command in the generated plan is executed by this module. Local commands
use `docker compose exec kafka` against the in-container listener
`kafka:29092` (the advertised host listener `localhost:19092` is not reachable
from inside the broker container; verified during the 2026-12-20 local
loopback drill). Cloud commands are templates with explicit REPLACE_WITH_
tokens and require a separate approved lab (reference 62). Secret values,
cluster ids and credentials are never generated.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .catalog import (
    CONTRACTS_ROOT,
    PACKAGE_ROOT,
    load_catalog,
    load_subjects,
    subject_entries,
)

SECRET_PATTERNS = [
    re.compile(r"lkc-[a-z0-9]{4,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    re.compile(r"(?i)\b(password|secret|token)\s*[:=]\s*['\"]?[A-Za-z0-9/+_-]{12,}"),
]
LOCAL_EXEC_BOOTSTRAP = "kafka:29092"
CONSOLE_NAVIGATION = [
    "Environments",
    "Cluster",
    "Topics",
    "Messages",
    "Schema",
    "Consumers",
    "ACLs",
    "Connectors",
]
CONSUMER_GROUPS = {
    "audit-service-ingest": [
        "ecom.catalog.v1",
        "ecom.orders.v1",
        "ecom.inventory.v1",
        "ecom.payments.v1",
        "ecom.invoices.v1",
        "ecom.notifications.v1",
        "ecom.analytics.v1",
    ],
    "notification-service-ingest": [
        "ecom.orders.v1",
        "ecom.payments.v1",
        "ecom.invoices.v1",
    ],
    "invoice-service-storage-consumer": ["ecom.invoices.storage.v1"],
}


def build_cli_plan(
    package_root: Path = PACKAGE_ROOT,
    contracts_root: Path = CONTRACTS_ROOT,
) -> dict[str, Any]:
    catalog = load_catalog(package_root)
    subjects = subject_entries(load_subjects(contracts_root))
    compose = "docker compose -f contracts/compose.yaml"
    kafka_exec = f"{compose} exec kafka /opt/kafka/bin"
    local_setup = [
        f"{compose} up -d",
        "curl -fsS http://127.0.0.1:18085/subjects",
        "python3 contracts/scripts/validate_contracts.py",
        "python3 contracts/scripts/verify_schema_registry.py",
    ]
    topic_commands: list[dict[str, Any]] = []
    describe_commands: list[str] = []
    for topic in catalog["topics"]:
        name = topic["name"]
        partitions = topic["partitions"]
        retention = topic["retentionMs"]
        local_command = (
            f"{kafka_exec}/kafka-topics.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
            f"--create --if-not-exists --topic {name} --partitions {partitions} "
            f"--replication-factor 1 --config cleanup.policy=delete "
            f"--config retention.ms={retention} --config min.insync.replicas=1"
        )
        cloud_command = (
            f"confluent kafka topic create {name} --partitions {partitions} "
            f"--config cleanup.policy=delete --config retention.ms={retention} "
            f"--config min.insync.replicas=2"
        )
        topic_commands.append(
            {
                "topic": name,
                "kind": topic["kind"],
                "planOnly": True,
                "localCommand": local_command,
                "cloudCommandPlanOnly": cloud_command,
            }
        )
        describe_commands.append(
            f"{kafka_exec}/kafka-topics.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
            f"--describe --topic {name}"
        )
    subject_commands: list[dict[str, Any]] = []
    for subject in sorted(subjects):
        entry = subjects[subject]
        schema_file = entry["schemaFile"]
        local_command = (
            "curl -fsS -X POST -H 'Content-Type: application/vnd.schemaregistry.v1+json' "
            f"--data \"{{\\\"schemaType\\\":\\\"JSON\\\",\\\"schema\\\":$(jq -Rs . < contracts/{schema_file})}}\" "
            f"http://127.0.0.1:18085/subjects/{subject}/versions"
        )
        cloud_command = (
            f"confluent schema-registry schema create --subject {subject} "
            f"--schema @contracts/{schema_file} --type json"
        )
        subject_commands.append(
            {
                "subject": subject,
                "topic": entry["topic"],
                "eventType": entry["eventType"],
                "planOnly": True,
                "localCommand": local_command,
                "cloudCommandPlanOnly": cloud_command,
            }
        )
    group_commands: list[dict[str, Any]] = []
    for group, topics in sorted(CONSUMER_GROUPS.items()):
        group_commands.append(
            {
                "group": group,
                "topics": topics,
                "describe": (
                    f"{kafka_exec}/kafka-consumer-groups.sh "
                    f"--bootstrap-server {LOCAL_EXEC_BOOTSTRAP} --group {group} --describe"
                ),
                "resetDryRun": (
                    f"{kafka_exec}/kafka-consumer-groups.sh "
                    f"--bootstrap-server {LOCAL_EXEC_BOOTSTRAP} --group {group} "
                    f"--reset-offsets --to-earliest --all-topics --dry-run"
                ),
                "operatorNote": "Offset reset requires explicit operator approval; plan shows --dry-run only.",
            }
        )
    local_consume = [
        {
            "topic": "ecom.orders.v1",
            "command": (
                f"{kafka_exec}/kafka-console-consumer.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
                "--topic ecom.orders.v1 --from-beginning --property print.key=true "
                "--property print.headers=true --property key.separator=:"
            ),
        },
        {
            "topic": "ecom.notification.dlq.v1",
            "command": (
                f"{kafka_exec}/kafka-console-consumer.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
                "--topic ecom.notification.dlq.v1 --from-beginning --property print.headers=true"
            ),
        },
    ]
    produce = {
        "topic": "ecom.orders.v1",
        "command": (
            f"{kafka_exec}/kafka-console-producer.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
            "--topic ecom.orders.v1 --property parse.key=true --property key.separator=:"
        ),
        "note": "Use a schema-valid line such as ord_3001:{\"eventType\":\"orders.order.placed.v1\"} only with a full envelope.",
    }
    acl_templates = [
        {
            "principal": "User:REPLACE_WITH_SERVICE_PRINCIPAL",
            "purpose": "producer write on a catalog topic",
            "localCommand": (
                f"{kafka_exec}/kafka-acls.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
                "--add --allow-principal User:REPLACE_WITH_SERVICE_PRINCIPAL "
                "--operation Write --topic ecom.orders.v1"
            ),
            "cloudCommandPlanOnly": (
                "confluent kafka acl create --allow --service-account "
                "REPLACE_WITH_SERVICE_ACCOUNT_ID --operation WRITE --topic ecom.orders.v1"
            ),
        },
        {
            "principal": "User:REPLACE_WITH_CONSUMER_PRINCIPAL",
            "purpose": "consumer read plus group",
            "localCommand": (
                f"{kafka_exec}/kafka-acls.sh --bootstrap-server {LOCAL_EXEC_BOOTSTRAP} "
                "--add --allow-principal User:REPLACE_WITH_CONSUMER_PRINCIPAL "
                "--operation Read --topic ecom.orders.v1 --group notification-service-ingest"
            ),
            "cloudCommandPlanOnly": (
                "confluent kafka acl create --allow --service-account "
                "REPLACE_WITH_SERVICE_ACCOUNT_ID --operation READ --topic ecom.orders.v1"
            ),
        },
    ]
    cloud_prerequisites = [
        "confluent environment list",
        "confluent environment use REPLACE_WITH_APPROVED_ENV_ID",
        "confluent kafka cluster list",
        "confluent kafka cluster use REPLACE_WITH_APPROVED_CLUSTER_ID",
        "confluent iam service-account list",
    ]
    cloud_topic_commands = [item["cloudCommandPlanOnly"] for item in topic_commands]
    cloud_subject_commands = [
        item["cloudCommandPlanOnly"] for item in subject_commands
    ]
    cloud_acl_commands = [
        item["cloudCommandPlanOnly"] for item in acl_templates
    ]
    return {
        "reference": "61",
        "executed": False,
        "localBrokerExecuted": False,
        "cloudActions": "NOT EXECUTED",
        "warning": (
            "Command plan only. Every broker, Schema Registry and Confluent Cloud "
            "command requires an approved isolated environment; cloud commands "
            "must be updated with approved identifiers before any later lab."
        ),
        "localSetup": local_setup,
        "topicCreatePlan": topic_commands,
        "topicDescribePlan": describe_commands,
        "schemaCompatibilityPlan": [
            "curl -fsS -X PUT -H 'Content-Type: application/vnd.schemaregistry.v1+json' "
            "--data '{\"compatibility\":\"BACKWARD_TRANSITIVE\"}' "
            "http://127.0.0.1:18085/config",
            "confluent schema-registry subject update --compatibility BACKWARD_TRANSITIVE "
            "--subject REPLACE_WITH_APPROVED_SUBJECT",
        ],
        "subjectRegisterPlan": subject_commands,
        "consumerGroupPlan": group_commands,
        "producePlan": produce,
        "consumePlan": local_consume,
        "aclPlan": acl_templates,
        "cloudPrerequisitesPlanOnly": cloud_prerequisites,
        "cloudTopicCommandsPlanOnly": cloud_topic_commands,
        "cloudSubjectCommandsPlanOnly": cloud_subject_commands,
        "cloudAclCommandsPlanOnly": cloud_acl_commands,
        "consoleNavigation": CONSOLE_NAVIGATION,
        "consoleNavigationPath": " → ".join(CONSOLE_NAVIGATION),
        "counts": {
            "topicsCreated": len(topic_commands),
            "subjectsRegistered": len(subject_commands),
            "consumerGroupsDescribed": len(group_commands),
            "aclTemplates": len(acl_templates),
        },
    }


def validate_cli_plan(
    plan: dict[str, Any],
    package_root: Path = PACKAGE_ROOT,
    contracts_root: Path = CONTRACTS_ROOT,
) -> list[str]:
    errors: list[str] = []
    catalog = load_catalog(package_root)
    subjects = subject_entries(load_subjects(contracts_root))
    catalog_names = {topic["name"] for topic in catalog["topics"]}
    if plan.get("executed") is not False:
        errors.append("plan must declare executed=false")
    if plan.get("cloudActions") != "NOT EXECUTED":
        errors.append("cloudActions must be NOT EXECUTED")
    if plan.get("localBrokerExecuted") is not False:
        errors.append("localBrokerExecuted must be false")
    create_topics = {item["topic"] for item in plan["topicCreatePlan"]}
    if create_topics != catalog_names:
        errors.append(
            f"topic create plan mismatch: {sorted(create_topics ^ catalog_names)}"
        )
    if len(plan["topicCreatePlan"]) != len(catalog_names):
        errors.append("topic create plan count mismatch")
    registered_subjects = {item["subject"] for item in plan["subjectRegisterPlan"]}
    if registered_subjects != set(subjects):
        errors.append("subject register plan does not match subjects.json")
    if len(plan["subjectRegisterPlan"]) != len(subjects):
        errors.append("subject register plan count mismatch")
    if len(plan["topicCreatePlan"]) != 11:
        errors.append("expected 11 topic create entries")
    if len(plan["subjectRegisterPlan"]) != 21:
        errors.append("expected 21 subject register entries")
    if plan["consoleNavigation"] != CONSOLE_NAVIGATION:
        errors.append("console navigation stages incomplete")
    for item in plan["topicCreatePlan"]:
        if "127.0.0.1" in item["localCommand"] or "0.0.0.0" in item["localCommand"]:
            errors.append(f"local topic command uses host bind address: {item['topic']}")
        if LOCAL_EXEC_BOOTSTRAP not in item["localCommand"]:
            errors.append(f"local topic command missing in-container bootstrap: {item['topic']}")
        if "localhost:9092" in item["localCommand"] or "localhost:19092" in item["localCommand"]:
            errors.append(f"local topic command uses container-unreachable host bootstrap: {item['topic']}")
        if item.get("planOnly") is not True:
            errors.append(f"topic command must be planOnly: {item['topic']}")
    for item in plan["subjectRegisterPlan"]:
        if "127.0.0.1:18085" not in item["localCommand"]:
            errors.append(f"local schema command not loopback: {item['subject']}")
        if item.get("planOnly") is not True:
            errors.append(f"schema command must be planOnly: {item['subject']}")
    all_text = repr(plan)
    for pattern in SECRET_PATTERNS:
        if pattern.search(all_text):
            errors.append(f"plan matches forbidden secret pattern: {pattern.pattern}")
    for group in plan["consumerGroupPlan"]:
        if "--dry-run" not in group["resetDryRun"]:
            errors.append(f"offset reset must be dry-run only: {group['group']}")
        if "--execute" in group["resetDryRun"]:
            errors.append(f"offset reset must not execute: {group['group']}")
    if any("--execute" in command for command in plan["cloudTopicCommandsPlanOnly"]):
        errors.append("cloud topic command must not execute")
    if "Environments" not in plan["consoleNavigation"] or "Connectors" not in plan["consoleNavigation"]:
        errors.append("console navigation missing required stages")
    return errors
