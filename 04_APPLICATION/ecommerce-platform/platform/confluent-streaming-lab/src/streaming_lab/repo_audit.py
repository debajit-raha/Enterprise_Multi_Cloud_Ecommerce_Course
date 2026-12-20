"""Static repository audit for reference 61 streaming contracts and services.

Reads repository files only. It does not start Docker, Kafka, Schema Registry
or any cloud client, and it records honest source/configuration gaps instead
of editing product code.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .catalog import (
    CONTRACTS_ROOT,
    FORBIDDEN_DOCUMENT_BYTES_KEYS,
    FORBIDDEN_PII_KEYS,
    PACKAGE_ROOT,
    PLATFORM_ROOT,
    WORKSPACE_ROOT,
    asyncapi_channel_names,
    subject_entries,
)

TERRAFORM_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
SERVICE_NAMES = [
    "catalog-service",
    "inventory-service",
    "invoice-service",
    "notification-service",
    "order-service",
    "payment-service",
]
CONSUMER_GROUP_EXPECTATIONS = {
    "notification-service": {
        "group": "notification-service-ingest",
        "topics": [
            "ecom.orders.v1",
            "ecom.payments.v1",
            "ecom.invoices.v1",
        ],
        "dlq": "ecom.notification.dlq.v1",
    },
    "audit-service": {
        "group": "audit-service-ingest",
        "topics": [
            "ecom.catalog.v1",
            "ecom.orders.v1",
            "ecom.inventory.v1",
            "ecom.payments.v1",
            "ecom.invoices.v1",
            "ecom.notifications.v1",
            "ecom.analytics.v1",
        ],
        "dlq": "ecom.audit.dlq.v1",
    },
}
INVOICE_STORAGE_GROUP = "invoice-service-storage-consumer"
INVOICE_STORAGE_TOPIC = "ecom.invoices.storage.v1"
INVOICE_STORAGE_DLQ = "ecom.invoices.storage.dlq.v1"

RECORDED_GAPS = [
    {
        "id": "GAP-TOPIC-IAC",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "No Terraform resources create or configure Kafka/Confluent topics, "
            "partitions, retention or cleanup policy; topic values live only in "
            "local compose defaults and this lab catalog."
        ),
        "impact": (
            "A broker could auto-create topics with unintended defaults; "
            "reference 62 must create topics from the approved catalog."
        ),
    },
    {
        "id": "GAP-ACL-IAC",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "No Terraform or repository config defines per-service service accounts, "
            "Kafka ACLs or least-privilege topic/group permissions."
        ),
        "impact": "Cloud authentication/authorization must be designed and proved in reference 62.",
    },
    {
        "id": "GAP-REPLICATION",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "Local compose uses single-node KRaft with replication factor 1 and "
            "min.insync.replicas 1; production RF/minISR exists only as a proposal."
        ),
        "impact": "Local durability/HA behavior is never claimed; cloud broker config must be verified.",
    },
    {
        "id": "GAP-AUTO-CREATE",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "contracts/compose.yaml enables KAFKA_AUTO_CREATE_TOPICS_ENABLE=true "
            "for local convenience; cloud guardrail disabling it is not enforced in repo infrastructure."
        ),
        "impact": "Approved cloud clusters must disable auto topic creation before workloads run.",
    },
    {
        "id": "GAP-RETENTION",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "Event topic retention and cleanup policies are not codified outside "
            "this lab catalog; no delete-records/replay window automation exists."
        ),
        "impact": "Replay/audit retention must be sized and approved per environment.",
    },
    {
        "id": "GAP-ANALYTICS-DLQ",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "Analytics service ProjectionEventParser skips malformed JSON records "
            "without a DLQ side output, as documented in its source comment."
        ),
        "impact": "A poison record cannot stop a partition, but it is silently dropped from analytics.",
    },
    {
        "id": "GAP-DLQ-SCHEMA",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "DLQ topics are not listed in subjects.json or AsyncAPI because they "
            "carry raw poison bytes plus dlq-* headers, not schema-valid envelopes."
        ),
        "impact": "Operators need a separate replay/quarantine procedure and validation before replay.",
    },
    {
        "id": "GAP-DLQ-NAMING",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "DLQ names are inconsistent with topic naming: ecom.notification.dlq.v1 "
            "is singular while the source topic is ecom.notifications.v1; "
            "ecom.audit.dlq.v1 has no ecom.audit.v1 source topic."
        ),
        "impact": "Operational tooling must not infer DLQ source topic from the name alone.",
    },
    {
        "id": "GAP-EXACTLY-ONCE",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "Outbox relay and consumers are at-least-once with idempotent ingestion; "
            "there are no Kafka transactions or exactly-once stream processing guarantees."
        ),
        "impact": "Duplicates are expected on crash/retry; consumers must dedupe by eventId.",
    },
    {
        "id": "GAP-COMPOSE-HEALTHCHECK",
        "status": "RECORDED - NOT FIXED",
        "finding": (
            "contracts/compose.yaml schema-registry healthcheck invokes curl, but the "
            "pinned confluentinc/cp-schema-registry:8.4.1 image does not include curl; "
            "docker compose up --wait reports the registry unhealthy even though its "
            "HTTP /subjects endpoint on 127.0.0.1:18085 returned 200. The real local "
            "loopback Kafka 4.4.0 + Schema Registry 8.4.1 drill was executed with "
            "up -d, direct HTTP readiness checks and down -v teardown; cloud registry "
            "proof remains NOT EXECUTED."
        ),
        "impact": (
            "Compose health gating is misleading until the healthcheck uses a probe "
            "present in the image; cloud Schema Registry compatibility evidence still "
            "requires approved reference 62."
        ),
    },
]


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _service_files(platform_root: Path, filename: str) -> list[Path]:
    files = []
    for path in (platform_root / "services").rglob(filename):
        parts = path.parts
        if "src" in parts and "main" in parts and "java" in parts:
            files.append(path)
    return sorted(files)


def _schema_required_keywords(schema: dict[str, Any], keys: set[str]) -> None:
    if isinstance(schema, dict):
        if isinstance(schema.get("required"), list):
            keys.update(item for item in schema["required"] if isinstance(item, str))
        for value in schema.values():
            _schema_required_keywords(value, keys)
    elif isinstance(schema, list):
        for item in schema:
            _schema_required_keywords(item, keys)


def run_audit(
    package_root: Path = PACKAGE_ROOT,
    platform_root: Path = PLATFORM_ROOT,
    contracts_root: Path = CONTRACTS_ROOT,
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def add(check_id: str, area: str, passed: bool, detail: str) -> None:
        checks.append(
            {
                "check_id": check_id,
                "area": area,
                "passed": bool(passed),
                "detail": detail,
            }
        )

    subjects_doc = json.loads(_read(contracts_root / "subjects.json") or "{}")
    subjects = subject_entries(subjects_doc)
    schema_dir = contracts_root / "schemas" / "events"
    schema_files = sorted(schema_dir.glob("*.json"))
    schemas = {
        path.name: json.loads(_read(path)) for path in schema_files
    }
    schema_texts = {path.name: _read(path) for path in schema_files}
    asyncapi_text = _read(contracts_root / "asyncapi" / "ecom-events.asyncapi.yaml")
    compose_text = _read(contracts_root / "compose.yaml")

    add("A01", "contracts", bool(subjects), "subjects.json parses with subjects list")
    add(
        "A02",
        "contracts",
        len(subjects) == 21,
        f"subjects count={len(subjects)}",
    )
    add(
        "A03",
        "contracts",
        subjects_doc.get("compatibility") == "BACKWARD_TRANSITIVE",
        f"root compatibility={subjects_doc.get('compatibility')}",
    )
    add(
        "A04",
        "contracts",
        bool(subjects)
        and all(
            entry.get("compatibility") == "BACKWARD_TRANSITIVE"
            for entry in subjects.values()
        ),
        "all subjects set BACKWARD_TRANSITIVE",
    )
    naming_ok = bool(subjects) and all(
        subject == f"{entry['topic']}-{entry['eventType']}-value"
        for subject, entry in subjects.items()
    )
    add("A05", "contracts", naming_ok, "subject naming is <topic>-<eventType>-value")
    add(
        "A06",
        "contracts",
        len(schema_files) == 21,
        f"schema files={len(schema_files)}",
    )
    missing_files = [
        entry["schemaFile"]
        for entry in subjects.values()
        if not (contracts_root / entry["schemaFile"]).is_file()
    ]
    add(
        "A07",
        "contracts",
        not missing_files,
        f"missing subject schema files={missing_files}",
    )
    subject_const_ok = all(
        entry["schemaFile"].split("/")[-1] in schemas
        and schemas[entry["schemaFile"].split("/")[-1]]["properties"][
            "schemaSubject"
        ].get("const")
        == subject
        for subject, entry in subjects.items()
    ) and bool(subjects)
    add(
        "A08",
        "contracts",
        subject_const_ok,
        "schemaSubject const matches subjects.json key",
    )
    event_type_ok = True
    producer_ok = True
    for subject, entry in subjects.items():
        schema = schemas.get(entry["schemaFile"].split("/")[-1])
        if not schema:
            event_type_ok = False
            producer_ok = False
            continue
        props = schema.get("properties", {})
        if props.get("eventType", {}).get("const") != entry["eventType"]:
            event_type_ok = False
        if props.get("producer", {}).get("const") != entry["producer"]:
            producer_ok = False
    add("A09", "contracts", event_type_ok, "eventType const matches subject entry")
    add("A10", "contracts", producer_ok, "producer const matches subject entry")
    distinct_topics = sorted({entry["topic"] for entry in subjects.values()})
    add(
        "A11",
        "contracts",
        len(distinct_topics) == 8,
        f"event topics in subjects={len(distinct_topics)}",
    )
    topic_pattern_ok = all(
        re.match(r"^ecom(?:\.[a-z0-9_]+)+\.v1$", topic)
        for topic in distinct_topics
    )
    add("A12", "contracts", topic_pattern_ok, "event topic names match ecom.*.v1")

    required_keys: set[str] = set()
    extra_props_ok = True
    for schema in schemas.values():
        _schema_required_keywords(schema, required_keys)
        if schema.get("additionalProperties") is not True:
            extra_props_ok = False
        payload = schema.get("properties", {}).get("payload", {})
        if payload.get("additionalProperties") is not True:
            extra_props_ok = False
    pii_required = sorted(required_keys & FORBIDDEN_PII_KEYS)
    bytes_required = sorted(required_keys & FORBIDDEN_DOCUMENT_BYTES_KEYS)
    add(
        "A13",
        "schema-safety",
        not pii_required,
        f"forbidden PII required fields={pii_required}",
    )
    add(
        "A14",
        "schema-safety",
        not bytes_required,
        f"forbidden document-bytes required fields={bytes_required}",
    )
    add(
        "A15",
        "schema-safety",
        extra_props_ok,
        "top-level and payload additionalProperties=true on all schemas",
    )

    channels = asyncapi_channel_names(contracts_root)
    add(
        "A16",
        "asyncapi",
        asyncapi_text.lstrip().startswith("asyncapi: 2.6.0"),
        "AsyncAPI version 2.6.0",
    )
    add("A17", "asyncapi", len(channels) == 8, f"channels={len(channels)}")
    add(
        "A18",
        "asyncapi",
        set(channels) == set(distinct_topics),
        "AsyncAPI channels match subject event topics",
    )
    add(
        "A19",
        "asyncapi",
        "localhost:19092" in asyncapi_text
        and "defaultContentType: application/json" in asyncapi_text,
        "AsyncAPI local server and JSON content type",
    )

    add(
        "A20",
        "compose",
        "apache/kafka:4.4.0@sha256:" in compose_text,
        "Apache Kafka 4.4.0 pinned by digest",
    )
    add(
        "A21",
        "compose",
        "confluentinc/cp-schema-registry:8.4.1@sha256:" in compose_text,
        "Confluent Schema Registry 8.4.1 pinned by digest",
    )
    add(
        "A22",
        "compose",
        "127.0.0.1:19092:9092" in compose_text
        and "127.0.0.1:18085:8081" in compose_text,
        "Kafka and Schema Registry bound to 127.0.0.1",
    )
    add(
        "A23",
        "compose",
        "KAFKA_PROCESS_ROLES: broker,controller" in compose_text,
        "single-node KRaft combined role",
    )
    add(
        "A24",
        "compose",
        'KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: "1"' in compose_text
        and 'KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR: "1"' in compose_text,
        "local internal topics replication factor 1",
    )
    add(
        "A25",
        "compose",
        'KAFKA_AUTO_CREATE_TOPICS_ENABLE: "true"' in compose_text,
        "local auto-create enabled for developer convenience; recorded as GAP-AUTO-CREATE",
    )
    add(
        "A26",
        "compose",
        compose_text.count("healthcheck:") >= 2,
        "Kafka and Schema Registry healthchecks present",
    )

    outbox_configs = _service_files(platform_root, "KafkaOutboxMessagingConfig.java")
    outbox_publishers = _service_files(platform_root, "OutboxEventPublisher.java")
    add(
        "A27",
        "producers",
        len(outbox_configs) == 6,
        f"KafkaOutboxMessagingConfig files={len(outbox_configs)}",
    )
    config_texts = [_read(path) for path in outbox_configs]
    add(
        "A28",
        "producers",
        len(config_texts) == 6
        and all('ProducerConfig.ACKS_CONFIG, "all"' in text for text in config_texts),
        "all six outbox producers use acks=all",
    )
    add(
        "A29",
        "producers",
        len(config_texts) == 6
        and all(
            'ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, "true"' in text
            for text in config_texts
        ),
        "all six outbox producers enable idempotence",
    )
    add(
        "A30",
        "producers",
        len(config_texts) == 6
        and all(
            'ProducerConfig.MAX_IN_FLIGHT_REQUESTS_PER_CONNECTION, "5"' in text
            for text in config_texts
        ),
        "all six producers keep max in-flight requests at 5",
    )
    add(
        "A31",
        "producers",
        len(config_texts) == 6
        and all(
            'ProducerConfig.DELIVERY_TIMEOUT_MS_CONFIG, "120000"' in text
            and 'ProducerConfig.REQUEST_TIMEOUT_MS_CONFIG, "30000"' in text
            for text in config_texts
        ),
        "all six producers use delivery timeout 120000 ms and request timeout 30000 ms",
    )
    outbox_yml_ok = True
    for config_path in outbox_configs:
        service = config_path.relative_to(platform_root / "services").parts[0]
        yml = _read(
            platform_root
            / "services"
            / service
            / "src"
            / "main"
            / "resources"
            / "application.yml"
        )
        if not (
            "OUTBOX_MAX_ATTEMPTS:10" in yml
            and "OUTBOX_BATCH_SIZE:50" in yml
            and "OUTBOX_SEND_TIMEOUT_MS:10000" in yml
        ):
            outbox_yml_ok = False
    add(
        "A32",
        "producers",
        outbox_yml_ok,
        "six services default outbox max attempts 10, batch 50, send timeout 10000 ms",
    )
    ddl_ok = True
    for service in [
        "inventory-service",
        "invoice-service",
        "notification-service",
        "order-service",
        "payment-service",
    ]:
        migration_dir = (
            platform_root
            / "services"
            / service
            / "src"
            / "main"
            / "resources"
            / "db"
            / "migration"
        )
        sql = _read(next(iter(sorted(migration_dir.glob("V1__*.sql"))), Path("/nonexistent")))
        required_sql = [
            "CREATE TABLE outbox",
            "event_id UUID NOT NULL UNIQUE",
            "attempts INTEGER NOT NULL DEFAULT 0",
            "last_error TEXT NULL",
            "WHERE published_at IS NULL",
        ]
        if not all(fragment in sql for fragment in required_sql):
            ddl_ok = False
    add(
        "A33",
        "producers",
        ddl_ok,
        "five SQL outbox tables have unique event_id, attempts, last_error and pending index",
    )
    catalog_repo = _read(
        platform_root
        / "services"
        / "catalog-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "catalog"
        / "outbox"
        / "CatalogOutboxRepository.java"
    )
    add(
        "A34",
        "producers",
        'conditionExpression("attribute_exists(PK) AND attribute_not_exists(PUBLISHED_AT)")'
        in catalog_repo
        and "OUTBOX#" in catalog_repo,
        "catalog DynamoDB outbox markPublished is conditional/idempotent",
    )
    publisher_texts = [_read(path) for path in outbox_publishers]
    add(
        "A35",
        "producers",
        len(publisher_texts) == 6
        and all(
            ".get(properties.getSendTimeoutMs(), TimeUnit.MILLISECONDS)" in text
            for text in publisher_texts
        ),
        "all six publishers publish synchronously with send timeout",
    )
    add(
        "A36",
        "producers",
        len(publisher_texts) == 6
        and all(
            "new ProducerRecord<>(" in text
            and "topic, message.aggregateId(), message.payloadJson()"
            in text.replace("\n", " ").replace("                ", "")
            for text in publisher_texts
        ),
        "all six publishers key records by aggregateId",
    )
    add(
        "A37",
        "producers",
        len(publisher_texts) == 6
        and all(
            'headers().add("eventId"' in text
            and 'headers().add("eventType"' in text
            and 'headers().add("traceparent"' in text
            for text in publisher_texts
        ),
        "all six publishers add eventId, eventType and traceparent headers",
    )

    consumer_expectations_ok = True
    consumer_details: dict[str, bool] = {}
    for service, expectation in CONSUMER_GROUP_EXPECTATIONS.items():
        yml = _read(
            platform_root
            / "services"
            / service
            / "src"
            / "main"
            / "resources"
            / "application.yml"
        )
        topics_line = ",".join(expectation["topics"])
        ok = (
            f"group-id: ${{KAFKA_CONSUMER_GROUP_ID:{expectation['group']}}}" in yml
            and topics_line in yml
            and expectation["dlq"] in yml
        )
        consumer_details[service] = ok
        consumer_expectations_ok = consumer_expectations_ok and ok
    add(
        "A38",
        "consumers",
        consumer_details.get("notification-service", False),
        "notification consumer defaults: group notification-service-ingest, orders/payments/invoices, DLQ",
    )
    add(
        "A39",
        "consumers",
        consumer_details.get("audit-service", False),
        "audit consumer defaults: group audit-service-ingest, seven topics, DLQ",
    )
    invoice_props = _read(
        platform_root
        / "services"
        / "invoice-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "invoice"
        / "config"
        / "InvoiceStorageEventProperties.java"
    )
    add(
        "A40",
        "consumers",
        f'groupId = "{INVOICE_STORAGE_GROUP}"' in invoice_props
        and f'topic = "{INVOICE_STORAGE_TOPIC}"' in invoice_props
        and f'dlqTopic = "{INVOICE_STORAGE_DLQ}"' in invoice_props,
        "invoice storage consumer defaults: group, topic and DLQ",
    )
    consumer_files = [
        platform_root
        / "services"
        / "notification-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "notification"
        / "consumer"
        / "NotificationEventConsumer.java",
        platform_root
        / "services"
        / "audit-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "audit"
        / "consumer"
        / "AuditEventConsumer.java",
        platform_root
        / "services"
        / "invoice-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "invoice"
        / "service"
        / "InvoiceStorageEventConsumer.java",
    ]
    consumer_texts = [_read(path) for path in consumer_files]
    add(
        "A41",
        "consumers",
        all("commitSync(Map.of(partition, nextOffset))" in text for text in consumer_texts),
        "notification, audit and invoice storage consumers manually commit offsets",
    )
    add(
        "A42",
        "consumers",
        all("consumer.seek(partition, record.offset())" in text for text in consumer_texts),
        "transient failures seek back and do not commit",
    )
    add(
        "A43",
        "consumers",
        all(
            "catch (IllegalArgumentException ex)" in text
            and "sendToDlq(record, ex)" in text
            for text in consumer_texts
        ),
        "poison IllegalArgumentException records go to DLQ",
    )
    add(
        "A44",
        "consumers",
        all(
            'dlq-error' in text
            and 'dlq-source-topic' in text
            and 'dlq-source-offset' in text
            and "record.headers().forEach(header -> dlqRecord.headers().add(header))"
            in text
            for text in consumer_texts
        ),
        "DLQ copies original headers and adds dlq-error/source metadata",
    )
    notification_service = _read(
        platform_root
        / "services"
        / "notification-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "notification"
        / "service"
        / "NotificationService.java"
    )
    audit_service = _read(
        platform_root
        / "services"
        / "audit-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "audit"
        / "service"
        / "AuditService.java"
    )
    audit_repo = _read(
        platform_root
        / "services"
        / "audit-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "audit"
        / "repository"
        / "JdbcAuditRepository.java"
    )
    add(
        "A45",
        "consumers",
        "findByEventId" in notification_service
        and "findRecordIdByEventId" in audit_service
        and "ON CONFLICT (event_id) DO NOTHING" in audit_repo,
        "notification and audit ingestion dedupe by eventId",
    )

    alerts = _read(platform_root / "platform" / "observability" / "prometheus" / "alerts.yml")
    add(
        "A46",
        "operations",
        "KafkaConsumerLagHigh" in alerts
        and "KafkaDlqMessageDetected" in alerts
        and "kafka_consumergroup_lag" in alerts,
        "Prometheus alerts cover Kafka consumer lag and DLQ messages",
    )
    tf_texts = []
    if TERRAFORM_ROOT.is_dir():
        tf_texts = [
            _read(path) for path in sorted(TERRAFORM_ROOT.rglob("*.tf"))
        ]
    terraform_all = "\n".join(tf_texts)
    add(
        "A47",
        "terraform",
        'variable "kafka_bootstrap_servers"' in terraform_all
        and 'var.kafka_bootstrap_servers != ""' in terraform_all,
        "runtime Terraform requires kafka_bootstrap_servers",
    )
    add(
        "A48",
        "terraform",
        "no localhost placeholder in ECS" in terraform_all,
        "runtime validation rejects localhost placeholder",
    )
    add(
        "A49",
        "terraform",
        not re.search(r'resource\s+"(?:confluent_|kafka_|aws_msk_)', terraform_all),
        "no Terraform-managed Kafka/Confluent topic or cluster resources exist (GAP-TOPIC-IAC)",
    )
    add(
        "A50",
        "terraform",
        not re.search(r'resource\s+"[a-z0-9_]*(?:kafka|confluent)[a-z0-9_]*_acl"', terraform_all),
        "no Terraform-managed Kafka ACL resources exist (GAP-ACL-IAC)",
    )
    ci_text = _read(platform_root / ".github" / "workflows" / "ci.yml")
    add(
        "A51",
        "ci",
        "verify-contracts.sh --with-schema-registry" in ci_text,
        "CI workflow runs contract validation with Schema Registry",
    )
    analytics_parser = _read(
        platform_root
        / "services"
        / "analytics-service"
        / "src"
        / "main"
        / "java"
        / "com"
        / "example"
        / "ecommerce"
        / "analytics"
        / "flink"
        / "ProjectionEventParser.java"
    )
    add(
        "A52",
        "source-gap",
        "Skipping malformed analytics event JSON" in analytics_parser
        and "DLQ side" in analytics_parser
        and "sendToDlq" not in analytics_parser,
        "analytics parser skips malformed records without a DLQ side output (GAP-ANALYTICS-DLQ)",
    )

    passed = sum(1 for check in checks if check["passed"])
    return {
        "reference": "61",
        "local_only": True,
        "cloud_actions": "NOT EXECUTED",
        "kafka_broker_executed": "NOT EXECUTED",
        "schema_registry_executed": "NOT EXECUTED",
        "docker_executed": "NOT EXECUTED",
        "terraform_plan_apply_destroy_executed": "NOT EXECUTED",
        "operator_local_loopback_drill": (
            "EXECUTED 2026-12-20 with Docker Compose and torn down; separate from this static audit"
        ),
        "checks_total": len(checks),
        "checks_passed": passed,
        "passed": passed == len(checks),
        "checks": checks,
        "recorded_gaps": RECORDED_GAPS,
    }
