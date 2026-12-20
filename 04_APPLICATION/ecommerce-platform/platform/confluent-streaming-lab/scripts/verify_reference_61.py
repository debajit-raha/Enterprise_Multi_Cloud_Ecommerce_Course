#!/usr/bin/env python3
"""Offline validator for reference 61 Confluent/data-streaming lab documentation.

Checks exact full-file doc sections against package files, required headings
and honest disclosures, 12 numbered high-contrast Mermaid diagrams, package
hygiene, config/fixture honesty, deterministic scenario evidence, static audit
and gaps, CLI plan, qualitative comparison, map row 61 and pointer 62
invariants. Never calls a cloud API, starts Docker or a broker, or reads
secrets.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "61-CONFLUENT_DATA_STREAMING_TOPICS_SCHEMAS_EVENTS_COMPARISON_HANDS_ON_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/confluent-streaming-lab"

PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/config/topic-catalog.json",
    f"{PACKAGE_RELATIVE}/config/schema-evolution.json",
    f"{PACKAGE_RELATIVE}/config/lab-scenarios.json",
    f"{PACKAGE_RELATIVE}/config/platform-comparison.json",
    f"{PACKAGE_RELATIVE}/config/checklist.json",
    f"{PACKAGE_RELATIVE}/fixtures/sample_events.json",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/__init__.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/schema_tools.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/partitions.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/catalog.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/pipeline.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/comparison.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/cli_plan.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/repo_audit.py",
    f"{PACKAGE_RELATIVE}/src/streaming_lab/scenarios.py",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/run_local_lab.py",
    f"{PACKAGE_RELATIVE}/scripts/validate_streaming_contracts.py",
    f"{PACKAGE_RELATIVE}/scripts/compare_platforms.py",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_61.py",
    f"{PACKAGE_RELATIVE}/tests/test_streaming_lab.py",
]
EXPECTED_FILES = PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 61 — Confluent Data Streaming: Topics, Schemas, Events and Platform Comparison Hands-On Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud-only lab procedure (documented only, NOT EXECUTED)",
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
    "Python `3.12.12`",
    "Terraform `1.17.2`",
    "127.0.0.1",
    "ECS Fargate",
    "Vault",
    "Consul",
    "Boundary",
    "Nomad",
    "Packer",
    "Apache Kafka `4.4.0`",
    "Schema Registry `8.4.1`",
    "Confluent Cloud",
    "Amazon MSK",
    "Amazon EventBridge",
    "Amazon SQS",
    "Amazon SNS",
    "Amazon Kinesis",
    "Azure Event Hubs",
    "Azure Service Bus",
    "Google Cloud Pub/Sub",
    "BACKWARD_TRANSITIVE",
    "subject",
    "outbox",
    "DLQ",
    "consumer group",
    "offset",
    "lag",
    "replay",
    "compaction",
    "tombstone",
    "ACL",
    "service account",
    "CLI",
    "Console",
    "reference `62`",
    "reference `63`",
    "approval",
    "budget",
    "zero cost",
    "not vendor benchmarks",
    "price",
]
REQUIRED_MERMAID_COUNT = 12


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 61 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 61\.(\d+) — ", doc, re.M)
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

    errors.extend(table_width_errors(doc, "doc 61"))
    return errors, len(sections), len(mermaid_blocks)


def validate_package_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    if not PACKAGE_ROOT.is_dir():
        return [f"confluent-streaming-lab package missing: {PACKAGE_ROOT}"]
    expected = {Path(path).relative_to(PACKAGE_RELATIVE).as_posix() for path in PACKAGE_FILES}
    actual: set[str] = set()
    for path in PACKAGE_ROOT.rglob("*"):
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache"} for part in relative_parts):
            errors.append(f"cache residue in streaming package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(PACKAGE_ROOT).as_posix()
        actual.add(relative)
        if path.suffix in {".sqlite", ".sqlite3", ".db", ".log"} or path.name.endswith(
            (".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm")
        ):
            errors.append(f"database/log residue in package: {relative}")
        if path.suffix in {".pyc", ".pyo"} or path.name in {
            "terraform.tfstate",
            "terraform.tfplan",
            "backend.hcl",
            "terraform.tfvars",
        }:
            errors.append(f"cache/state residue in package: {relative}")
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"missing confluent-streaming-lab files: {missing}")
    if extra:
        errors.append(f"unexpected files in confluent-streaming-lab package: {extra}")
    return errors


def validate_configs_and_lab() -> list[str]:
    errors: list[str] = []
    paths = {
        "catalog": PACKAGE_ROOT / "config" / "topic-catalog.json",
        "evolution": PACKAGE_ROOT / "config" / "schema-evolution.json",
        "scenarios": PACKAGE_ROOT / "config" / "lab-scenarios.json",
        "comparison": PACKAGE_ROOT / "config" / "platform-comparison.json",
        "checklist": PACKAGE_ROOT / "config" / "checklist.json",
        "samples": PACKAGE_ROOT / "fixtures" / "sample_events.json",
    }
    loaded: dict[str, dict] = {}
    for label, path in paths.items():
        if not path.is_file():
            errors.append(f"{label} JSON missing: {path}")
            continue
        try:
            loaded[label] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{label} JSON cannot be parsed: {error}")
    if len(loaded) != len(paths):
        return errors

    catalog = loaded["catalog"]
    if catalog.get("catalogVersion") != 1 or catalog.get("cloudActions") != "NOT EXECUTED":
        errors.append("topic catalog must declare catalogVersion 1 and cloudActions NOT EXECUTED")
    local_broker = catalog.get("localBroker", {})
    if "apache/kafka:4.4.0@sha256:" not in str(local_broker.get("image", "")):
        errors.append("topic catalog must pin Apache Kafka 4.4.0 by digest")
    if "confluentinc/cp-schema-registry:8.4.1@sha256:" not in str(
        local_broker.get("schemaRegistryImage", "")
    ):
        errors.append("topic catalog must pin Schema Registry 8.4.1 by digest")
    if local_broker.get("bootstrap") != "127.0.0.1:19092":
        errors.append("topic catalog local bootstrap must stay 127.0.0.1:19092")
    if local_broker.get("schemaRegistry") != "http://127.0.0.1:18085":
        errors.append("topic catalog local Schema Registry must stay loopback 18085")
    if catalog.get("schemaPolicy", {}).get("compatibility") != "BACKWARD_TRANSITIVE":
        errors.append("topic catalog schema policy must be BACKWARD_TRANSITIVE")
    if catalog.get("productionGuardrails", {}).get("autoCreateTopicsEnabled") is not False:
        errors.append("production guardrails must disable auto topic creation")
    if catalog.get("productionGuardrails", {}).get("replicationFactor") != 3:
        errors.append("production proposal must use replication factor 3")
    if catalog.get("productionGuardrails", {}).get("minInsyncReplicas") != 2:
        errors.append("production proposal must use min.insync.replicas 2")
    topics = catalog.get("topics", [])
    if len(topics) != 11:
        errors.append(f"catalog must define 11 topics, got {len(topics)}")
    event_topics = [topic for topic in topics if topic.get("kind") == "event"]
    dlq_topics = [topic for topic in topics if topic.get("kind") == "dlq"]
    if len(event_topics) != 8 or len(dlq_topics) != 3:
        errors.append("catalog must define 8 event topics and 3 DLQ topics")
    for topic in topics:
        if topic.get("cleanupPolicy") != "delete":
            errors.append(f"catalog topic {topic.get('name')} must use cleanup.policy=delete")
        if topic.get("local", {}).get("replicationFactor") != 1:
            errors.append(f"catalog topic {topic.get('name')} local RF must be 1")
        if topic.get("local", {}).get("minInsyncReplicas") != 1:
            errors.append(f"catalog topic {topic.get('name')} local minISR must be 1")
        if topic.get("productionProposal", {}).get("replicationFactor") != 3:
            errors.append(f"catalog topic {topic.get('name')} production RF proposal must be 3")
        if topic.get("productionProposal", {}).get("minInsyncReplicas") != 2:
            errors.append(f"catalog topic {topic.get('name')} production minISR proposal must be 2")
        if not topic.get("key"):
            errors.append(f"catalog topic {topic.get('name')} must document a key choice")
        if topic.get("kind") == "event":
            if not isinstance(topic.get("partitions"), int) or topic["partitions"] <= 0:
                errors.append(f"event topic {topic.get('name')} must have positive partitions")
            if not isinstance(topic.get("retentionMs"), int) or topic["retentionMs"] <= 0:
                errors.append(f"event topic {topic.get('name')} must have positive retentionMs")

    evolution = loaded["evolution"]
    if evolution.get("evolutionPolicy", {}).get("compatibility") != "BACKWARD_TRANSITIVE":
        errors.append("schema evolution config must declare BACKWARD_TRANSITIVE")
    cases = evolution.get("cases", [])
    compatible = [case for case in cases if case.get("expected") == "COMPATIBLE"]
    breaking = [case for case in cases if case.get("expected") == "BREAKING"]
    if len(cases) != 8 or len(compatible) != 3 or len(breaking) != 5:
        errors.append("schema evolution config must define 8 cases: 3 compatible and 5 breaking")

    scenario_config = loaded["scenarios"]
    if scenario_config.get("cloudActions") != "NOT EXECUTED" or scenario_config.get("localOnly") is not True:
        errors.append("lab scenarios must be localOnly true with cloudActions NOT EXECUTED")
    expected_scenarios = {
        "catalog_integrity",
        "sample_event_validation",
        "schema_evolution",
        "partition_ordering",
        "consumer_rebalance",
        "offset_lag_replay",
        "outbox_relay_retry",
        "compaction_tombstone",
        "dlq_replay",
        "cli_plan",
    }
    if set(scenario_config.get("scenarios", {})) != expected_scenarios:
        errors.append("lab scenarios must define exactly the ten local scenarios")

    comparison = loaded["comparison"]
    if len(comparison.get("platforms", [])) != 9:
        errors.append("platform comparison must define 9 platforms")
    weights = comparison.get("weights", {})
    if abs(sum(float(value) for value in weights.values()) - 1.0) > 1e-9:
        errors.append("platform comparison weights must sum to 1.0")
    if len(comparison.get("nonEquivalenceWarnings", [])) < 5:
        errors.append("platform comparison must list at least 5 non-equivalence warnings")
    if len(comparison.get("decisionGuide", [])) < 4:
        errors.append("platform comparison must include a decision guide")
    if "not vendor benchmarks" not in str(comparison.get("scope", "")).lower():
        errors.append("platform comparison scope must disclaim vendor benchmarks and price quotes")
    for platform in comparison.get("platforms", []):
        for key in ("pros", "cons", "impact"):
            if not platform.get(key):
                errors.append(f"platform {platform.get('id')} missing {key}")

    checklist = loaded["checklist"]
    areas = checklist.get("areas", [])
    items = [item for area in areas for item in area.get("items", [])]
    if checklist.get("cloudActions") != "NOT EXECUTED":
        errors.append("checklist must declare cloudActions NOT EXECUTED")
    if len(areas) != 10 or len(items) != 16:
        errors.append(f"checklist must have 16 items across 10 areas, got {len(items)}/{len(areas)}")
    if [item.get("id") for item in items] != [f"S61-{number:02d}" for number in range(1, 17)]:
        errors.append("checklist items must be ordered S61-01 through S61-16")
    if not all("NOT EXECUTED" in str(item.get("cloudEvidence", "")) for item in items):
        errors.append("every checklist cloudEvidence must include NOT EXECUTED")
    if not all(item.get("localEvidence") for item in items):
        errors.append("every checklist item must record local evidence")

    samples = loaded["samples"]
    if len(samples.get("events", [])) != 21:
        errors.append("sample fixture must define 21 events")

    sys.path.insert(0, str(PACKAGE_ROOT / "src"))
    try:
        from streaming_lab.catalog import catalog_checks, validate_sample_events
        from streaming_lab.cli_plan import build_cli_plan, validate_cli_plan
        from streaming_lab.comparison import evaluate_comparison
        from streaming_lab.repo_audit import run_audit
        from streaming_lab.scenarios import run_all_scenarios
    except Exception as error:
        errors.append(f"streaming_lab modules cannot be imported: {error}")
        return errors

    catalog_results = catalog_checks(PACKAGE_ROOT)
    failed_catalog = [item for item in catalog_results if not item.passed]
    if len(catalog_results) != 20 or failed_catalog:
        errors.append(f"catalog checks did not all pass: {len(catalog_results)} total, {failed_catalog}")

    sample_report = validate_sample_events(PACKAGE_ROOT)
    if (
        sample_report.get("events") != 21
        or sample_report.get("validated") != 21
        or sample_report.get("subjects") != 21
        or sample_report.get("errors")
        or sample_report.get("pii_hits")
    ):
        errors.append(f"sample events did not validate 21/21 cleanly: {sample_report}")

    audit = run_audit(PACKAGE_ROOT)
    if (
        audit.get("checks_total") != 52
        or audit.get("checks_passed") != 52
        or audit.get("cloud_actions") != "NOT EXECUTED"
        or audit.get("kafka_broker_executed") != "NOT EXECUTED"
        or audit.get("schema_registry_executed") != "NOT EXECUTED"
        or audit.get("docker_executed") != "NOT EXECUTED"
    ):
        errors.append(
            f"static audit must pass 52/52 with NOT EXECUTED statuses, got "
            f"{audit.get('checks_passed')}/{audit.get('checks_total')}"
        )
    gap_ids = {gap.get("id") for gap in audit.get("recorded_gaps", [])}
    expected_gap_ids = {
        "GAP-TOPIC-IAC",
        "GAP-ACL-IAC",
        "GAP-REPLICATION",
        "GAP-AUTO-CREATE",
        "GAP-RETENTION",
        "GAP-ANALYTICS-DLQ",
        "GAP-DLQ-SCHEMA",
        "GAP-DLQ-NAMING",
        "GAP-EXACTLY-ONCE",
        "GAP-COMPOSE-HEALTHCHECK",
    }
    if gap_ids != expected_gap_ids:
        errors.append(f"recorded gap IDs differ from expected set: {sorted(gap_ids)}")
    if not all(
        gap.get("status") in {"RECORDED - NOT FIXED", "NOT EXECUTED"}
        for gap in audit.get("recorded_gaps", [])
    ):
        errors.append("recorded gaps must keep honest recorded/NOT EXECUTED statuses")

    evidence = run_all_scenarios(PACKAGE_ROOT)
    if (
        evidence.get("overall_passed") is not True
        or evidence.get("scenario_count") != 10
        or evidence.get("scenarios_passed") != 10
        or evidence.get("checks_total") != 108
        or evidence.get("checks_passed") != 108
        or evidence.get("cloud_actions") != "NOT EXECUTED"
        or evidence.get("kafka_broker_executed") != "NOT EXECUTED"
        or evidence.get("schema_registry_executed") != "NOT EXECUTED"
    ):
        errors.append(
            "streaming scenarios must pass 10/10 and 108/108 checks with NOT EXECUTED statuses"
        )

    comparison_result = evaluate_comparison(PACKAGE_ROOT)
    if (
        comparison_result.get("passed") is not True
        or comparison_result.get("platform_count") != 9
        or comparison_result.get("cloud_actions") != "NOT EXECUTED"
        or comparison_result.get("benchmark_claim") is not False
        or comparison_result.get("price_claim") is not False
        or comparison_result.get("ranked", [{}])[0].get("id") != "confluent-cloud"
    ):
        errors.append(f"qualitative comparison did not pass: {comparison_result.get('errors')}")

    plan = build_cli_plan(PACKAGE_ROOT)
    plan_errors = validate_cli_plan(plan)
    counts = plan.get("counts", {})
    if (
        plan_errors
        or plan.get("executed") is not False
        or plan.get("localBrokerExecuted") is not False
        or plan.get("cloudActions") != "NOT EXECUTED"
        or counts.get("topicsCreated") != 11
        or counts.get("subjectsRegistered") != 21
        or counts.get("consumerGroupsDescribed") != 3
        or counts.get("aclTemplates") != 2
    ):
        errors.append(f"CLI plan validation failed or counts changed: {plan_errors} {counts}")
    if plan.get("consoleNavigationPath") != (
        "Environments → Cluster → Topics → Messages → Schema → Consumers → ACLs → Connectors"
    ):
        errors.append("CLI/Console plan navigation path changed")
    return errors


def validate_lab_static_guardrails() -> list[str]:
    errors: list[str] = []

    def text(name: str) -> str:
        path = PACKAGE_ROOT / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    scenarios = text("src/streaming_lab/scenarios.py")
    for token in (
        "run_all_scenarios",
        "NOT EXECUTED",
        "local_only",
        "catalog_integrity",
        "sample_event_validation",
        "schema_evolution",
        "partition_ordering",
        "consumer_rebalance",
        "offset_lag_replay",
        "outbox_relay_retry",
        "compaction_tombstone",
        "dlq_replay",
        "cli_plan",
    ):
        if token not in scenarios:
            errors.append(f"scenarios.py missing lab contract: {token}")

    audit = text("src/streaming_lab/repo_audit.py")
    for token in (
        "RECORDED_GAPS",
        "GAP-TOPIC-IAC",
        "GAP-ACL-IAC",
        "GAP-ANALYTICS-DLQ",
        "GAP-COMPOSE-HEALTHCHECK",
        "NOT EXECUTED",
    ):
        if token not in audit:
            errors.append(f"repo_audit.py missing gap/status contract: {token}")

    cli_plan = text("src/streaming_lab/cli_plan.py")
    for token in (
        "REPLACE_WITH_",
        "--dry-run",
        "localBrokerExecuted",
        "cloudActions",
        "NOT EXECUTED",
        "Environments",
        "Connectors",
        "kafka:29092",
    ):
        if token not in cli_plan:
            errors.append(f"cli_plan.py missing plan-only contract: {token}")

    schema_tools = text("src/streaming_lab/schema_tools.py")
    for token in (
        "validate_instance",
        "check_backward_compatibility",
        "IncompatibleSchemaError",
        "BACKWARD_TRANSITIVE",
        "not call a",
    ):
        if token not in schema_tools:
            errors.append(f"schema_tools.py missing offline validation contract: {token}")

    runner = text("scripts/run-local-validation.sh")
    for token in (
        "PYTHONDONTWRITEBYTECODE=1",
        "run_local_lab.py",
        "validate_streaming_contracts.py",
        "compare_platforms.py",
        "verify_secrets_scan.py",
        "verify_terraform_structure.py",
        "verify_reference_61.py",
        "NOT EXECUTED",
    ):
        if token not in runner:
            errors.append(f"run-local-validation.sh missing stage contract: {token}")

    scanner = text("scripts/scan_project.py")
    for token in (
        "FORBIDDEN_NAMES",
        "FORBIDDEN_SUFFIXES",
        "FORBIDDEN_PATTERNS",
        "STREAMING LAB SCAN PASSED",
    ):
        if token not in scanner:
            errors.append(f"scan_project.py missing scanner contract: {token}")

    for name, tokens in (
        ("scripts/run_local_lab.py", ("run_all_scenarios", "cloud_actions")),
        (
            "scripts/validate_streaming_contracts.py",
            ("validate_sample_events", "run_audit", "recorded_gaps"),
        ),
        ("scripts/compare_platforms.py", ("evaluate_comparison", "benchmark_claim")),
    ):
        body = text(name)
        for token in tokens:
            if token not in body:
                errors.append(f"{name} missing expected wiring: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_61 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 61 |")
            and "61-CONFLUENT_DATA_STREAMING_TOPICS_SCHEMAS_EVENTS_COMPARISON_HANDS_ON_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_61:
        errors.append("service map row 61 registry entry is missing")
    else:
        if "PLANNED" in row_61 or "NOT CREATED" in row_61:
            errors.append("service map row 61 still marks reference 61 as planned/not created")
        if "NOT EXECUTED" not in row_61:
            errors.append("service map row 61 must preserve honest NOT EXECUTED cloud status")
        if "LOCAL" not in row_61.upper():
            errors.append("service map row 61 must record local validation evidence")
    for row_number, filename in (
        ("60", "60-SYSTEM_DESIGN_PUBLIC_PRIVATE_RATE_LIMITING_AUTOSCALING_RESILIENCE_LAB_FULL_REFERENCE.md"),
        ("59", "59-HASHICORP_CERTIFICATION_HANDSON_PATH_VAULT_CONSUL_PACKER_BOUNDARY_NOMAD_FULL_REFERENCE.md"),
        ("58", "58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md"),
        ("57", "57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md"),
        ("56", "56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md"),
        ("55", "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md"),
        ("54", "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("53", "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("52", "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"),
        ("51", "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"),
        ("51A", "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"),
    ):
        if f"| {row_number} |" not in map_text or filename not in map_text:
            errors.append(f"service map row {row_number} was modified or removed")
    if "reference **`62`**" not in map_text and "reference `62`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 62")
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
    errors.extend(validate_package_files_and_hygiene())
    errors.extend(validate_configs_and_lab())
    errors.extend(validate_lab_static_guardrails())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 61 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, streaming lab guardrails, "
        "topic/schema/event/audit/scenario/CLI-plan/comparison honesty, "
        "no cache/DB/log residue, turn record at end, map row 61/rows 60-51A preserved and pointer 62."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
