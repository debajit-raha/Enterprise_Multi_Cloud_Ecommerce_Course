"""Loads the reference 61 catalog, repository contracts and sample fixtures.

All paths are resolved relative to this package and the repository; nothing
here mutates product files, contacts a broker or reads credentials.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .schema_tools import validate_instance

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
PLATFORM_ROOT = Path(__file__).resolve().parents[4]
WORKSPACE_ROOT = Path(__file__).resolve().parents[6]
CONTRACTS_ROOT = PLATFORM_ROOT / "contracts"
ENVELOPE_REQUIRED = [
    "eventId",
    "eventType",
    "eventVersion",
    "occurredAt",
    "producer",
    "aggregateType",
    "aggregateId",
    "correlationId",
    "schemaSubject",
    "payload",
]
FORBIDDEN_PII_KEYS = {
    "email",
    "emailAddress",
    "phone",
    "phoneNumber",
    "cardNumber",
    "pan",
    "cvv",
    "trackData",
}
FORBIDDEN_DOCUMENT_BYTES_KEYS = {
    "bytes",
    "documentBytes",
    "fileContent",
    "contentBase64",
    "rawDocument",
}
SUBJECT_PATTERN = re.compile(r"^(?P<topic>ecom\.[a-z0-9.]+\.v1)-(?P<event>[a-z0-9_.]+\.v1)-value$")
TOPIC_PATTERN = re.compile(r"^ecom(?:\.[a-z0-9_]+)+\.v1$")


@dataclass(frozen=True)
class Check:
    check_id: str
    passed: bool
    detail: str
    area: str = "catalog"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_catalog(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "config" / "topic-catalog.json")


def load_subjects(contracts_root: Path = CONTRACTS_ROOT) -> dict[str, Any]:
    return load_json(contracts_root / "subjects.json")


def load_sample_events(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "fixtures" / "sample_events.json")


def load_evolution_cases(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "config" / "schema-evolution.json")


def load_scenarios(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "config" / "lab-scenarios.json")


def load_comparison(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "config" / "platform-comparison.json")


def load_checklist(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    return load_json(package_root / "config" / "checklist.json")


def topic_map(catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {topic["name"]: topic for topic in catalog["topics"]}


def event_topics(catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        topic["name"]: topic
        for topic in catalog["topics"]
        if topic["kind"] == "event"
    }


def dlq_topics(catalog: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        topic["name"]: topic
        for topic in catalog["topics"]
        if topic["kind"] == "dlq"
    }


def subject_entries(subjects: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {entry["subject"]: entry for entry in subjects["subjects"]}


def asyncapi_channel_names(contracts_root: Path = CONTRACTS_ROOT) -> list[str]:
    text = (contracts_root / "asyncapi" / "ecom-events.asyncapi.yaml").read_text(
        encoding="utf-8"
    )
    in_channels = False
    channels: list[str] = []
    for line in text.splitlines():
        if line.startswith("channels:"):
            in_channels = True
            continue
        if in_channels and line and not line.startswith(" "):
            break
        if in_channels:
            match = re.match(r"^  (ecom\.[a-z0-9.]+\.v1):\s*$", line)
            if match:
                channels.append(match.group(1))
    return channels


def schema_path(contracts_root: Path, entry: dict[str, Any]) -> Path:
    return contracts_root / entry["schemaFile"]


def _walk_keys(value: Any) -> list[str]:
    keys: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            keys.append(key)
            keys.extend(_walk_keys(child))
    elif isinstance(value, list):
        for child in value:
            keys.extend(_walk_keys(child))
    return keys


def validate_sample_events(
    package_root: Path = PACKAGE_ROOT,
    contracts_root: Path = CONTRACTS_ROOT,
) -> dict[str, Any]:
    subjects = subject_entries(load_subjects(contracts_root))
    samples = load_sample_events(package_root)["events"]
    catalog_topics = topic_map(load_catalog(package_root))
    errors: list[str] = []
    validated = 0
    pii_hits: list[str] = []
    for event in samples:
        event_type = event["eventType"]
        subject = event["subject"]
        envelope = event["envelope"]
        entry = subjects.get(subject)
        if entry is None:
            errors.append(f"{event_type}: subject {subject} missing from subjects.json")
            continue
        if envelope.get("eventType") != event_type:
            errors.append(f"{event_type}: envelope eventType mismatch")
        if envelope.get("schemaSubject") != subject:
            errors.append(f"{event_type}: envelope schemaSubject mismatch")
        path = schema_path(contracts_root, entry)
        if not path.is_file():
            errors.append(f"{event_type}: schema file missing {path}")
            continue
        schema = load_json(path)
        instance_errors = validate_instance(envelope, schema)
        if instance_errors:
            errors.append(f"{event_type}: " + "; ".join(instance_errors))
        else:
            validated += 1
        if event["topic"] != entry["topic"]:
            errors.append(f"{event_type}: fixture topic does not match subject topic")
        topic = catalog_topics.get(event["topic"])
        if topic is None:
            errors.append(f"{event_type}: topic missing from catalog")
        elif subject not in topic["schemaSubjects"]:
            errors.append(f"{event_type}: subject not listed on catalog topic")
        if event["key"] != envelope.get("aggregateId"):
            errors.append(f"{event_type}: key does not equal aggregateId")
        headers = event["headers"]
        if headers.get("eventId") != envelope.get("eventId"):
            errors.append(f"{event_type}: header eventId mismatch")
        if headers.get("eventType") != envelope.get("eventType"):
            errors.append(f"{event_type}: header eventType mismatch")
        if headers.get("correlationId") != envelope.get("correlationId"):
            errors.append(f"{event_type}: header correlationId mismatch")
        if headers.get("schemaSubject") != envelope.get("schemaSubject"):
            errors.append(f"{event_type}: header schemaSubject mismatch")
        for key in _walk_keys(envelope):
            if key in FORBIDDEN_PII_KEYS or key in FORBIDDEN_DOCUMENT_BYTES_KEYS:
                pii_hits.append(f"{event_type}:{key}")
    if len(samples) != len(subjects):
        errors.append(
            f"sample count {len(samples)} does not match subject count {len(subjects)}"
        )
    if len({event["eventType"] for event in samples}) != len(samples):
        errors.append("duplicate eventType in fixture")
    if len({event["envelope"]["eventId"] for event in samples}) != len(samples):
        errors.append("duplicate eventId in fixture")
    return {
        "events": len(samples),
        "validated": validated,
        "subjects": len(subjects),
        "errors": errors,
        "pii_hits": pii_hits,
    }


def catalog_checks(
    package_root: Path = PACKAGE_ROOT,
    contracts_root: Path = CONTRACTS_ROOT,
) -> list[Check]:
    catalog = load_catalog(package_root)
    subjects_doc = load_subjects(contracts_root)
    subjects = subject_entries(subjects_doc)
    topics = topic_map(catalog)
    event_map = event_topics(catalog)
    dlq_map = dlq_topics(catalog)
    checks: list[Check] = []

    checks.append(
        Check(
            "C01",
            len(topics) == len(catalog["topics"]),
            f"{len(topics)} unique topics of {len(catalog['topics'])} entries",
        )
    )
    checks.append(
        Check("C02", len(event_map) == 8, f"event topics={len(event_map)}")
    )
    checks.append(Check("C03", len(dlq_map) == 3, f"dlq topics={len(dlq_map)}"))
    local_ok = all(
        topic["local"]["replicationFactor"] == 1
        and topic["local"]["minInsyncReplicas"] == 1
        for topic in catalog["topics"]
    )
    checks.append(
        Check("C04", local_ok, "local RF=1/min.insync.replicas=1 on all topics")
    )
    prod_ok = all(
        topic["productionProposal"]["replicationFactor"] == 3
        and topic["productionProposal"]["minInsyncReplicas"] == 2
        and topic["productionProposal"]["minInsyncReplicas"]
        <= topic["productionProposal"]["replicationFactor"]
        for topic in catalog["topics"]
    )
    checks.append(
        Check("C05", prod_ok, "production proposal RF=3/minISR=2 on all topics")
    )
    delete_ok = all(
        topic["cleanupPolicy"] == "delete" for topic in catalog["topics"]
    )
    checks.append(Check("C06", delete_ok, "all catalog topics use delete cleanup"))
    retention_ok = all(
        isinstance(topic["retentionMs"], int) and topic["retentionMs"] > 0
        for topic in catalog["topics"]
    )
    checks.append(Check("C07", retention_ok, "all topic retention values positive"))
    partition_ok = all(
        isinstance(topic["partitions"], int) and topic["partitions"] > 0
        for topic in catalog["topics"]
    )
    checks.append(Check("C08", partition_ok, "all topic partition counts positive"))
    event_subjects_ok = all(
        topic["schemaSubjects"] for topic in event_map.values()
    )
    checks.append(
        Check("C09", event_subjects_ok, "every event topic lists schema subjects")
    )
    unknown_subjects = sorted(
        subject
        for topic in catalog["topics"]
        for subject in topic["schemaSubjects"]
        if subject not in subjects
    )
    checks.append(
        Check(
            "C10",
            not unknown_subjects,
            f"catalog subjects missing from subjects.json: {unknown_subjects}",
        )
    )
    unknown_topics = sorted(
        subject
        for subject, entry in subjects.items()
        if entry["topic"] not in event_map
    )
    checks.append(
        Check(
            "C11",
            not unknown_topics,
            f"subject topics missing from event catalog: {unknown_topics}",
        )
    )
    naming_errors = []
    for subject, entry in subjects.items():
        match = SUBJECT_PATTERN.match(subject)
        if not match or match.group("topic") != entry["topic"] or match.group("event") != entry["eventType"]:
            naming_errors.append(subject)
        if subject != f"{entry['topic']}-{entry['eventType']}-value":
            naming_errors.append(subject)
    checks.append(
        Check("C12", not naming_errors, f"subject naming issues: {naming_errors}")
    )
    compat_ok = (
        subjects_doc.get("compatibility") == "BACKWARD_TRANSITIVE"
        and all(
            entry.get("compatibility") == "BACKWARD_TRANSITIVE"
            for entry in subjects_doc["subjects"]
        )
    )
    checks.append(
        Check("C13", compat_ok, "all subjects use BACKWARD_TRANSITIVE compatibility")
    )
    channels = asyncapi_channel_names(contracts_root)
    checks.append(
        Check(
            "C14",
            set(channels) == set(event_map) and len(channels) == 8,
            f"asyncapi channels={sorted(channels)}",
        )
    )
    topic_name_ok = all(TOPIC_PATTERN.match(name) for name in topics)
    checks.append(
        Check("C15", topic_name_ok, "all topic names follow ecom.*.v1 naming")
    )
    dlq_not_subjects = all(name not in subjects for name in dlq_map)
    checks.append(
        Check(
            "C16",
            dlq_not_subjects,
            "DLQ topics intentionally carry raw poison bytes and are not in subjects.json",
        )
    )
    sample_report = validate_sample_events(package_root, contracts_root)
    checks.append(
        Check(
            "C17",
            sample_report["events"] == 21 and sample_report["validated"] == 21,
            f"sample events validated={sample_report['validated']}/{sample_report['events']}",
        )
    )
    checks.append(
        Check(
            "C18",
            not sample_report["errors"],
            f"sample errors={sample_report['errors'][:3]}",
        )
    )
    checks.append(
        Check(
            "C19",
            not sample_report["pii_hits"],
            f"forbidden PII/document-bytes keys={sample_report['pii_hits']}",
        )
    )
    guardrails = catalog.get("productionGuardrails", {})
    checks.append(
        Check(
            "C20",
            guardrails.get("autoCreateTopicsEnabled") is False
            and catalog.get("localBroker", {}).get("autoCreateTopics") is True,
            "local auto-create true is documented as local-only; production guardrail disables it",
        )
    )
    return checks
