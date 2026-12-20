#!/usr/bin/env python3
"""Offline validator for reference 60 system-design lab documentation.

Checks exact full-file doc sections against package files, required headings
and honest disclosures, 10 numbered high-contrast Mermaid diagrams, package
hygiene, config/fixture honesty, capacity arithmetic, map row 60 and pointer
61 invariants. Never calls a cloud API, starts a listener or reads secrets.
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
    "60-SYSTEM_DESIGN_PUBLIC_PRIVATE_RATE_LIMITING_AUTOSCALING_RESILIENCE_LAB_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/system-design-lab"

PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/config/checklist.json",
    f"{PACKAGE_RELATIVE}/config/load_scenarios.json",
    f"{PACKAGE_RELATIVE}/config/resilience-policy.json",
    f"{PACKAGE_RELATIVE}/config/topology-contract.json",
    f"{PACKAGE_RELATIVE}/fixtures/capacity_review.json",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/__init__.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/primitives.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/lab_server.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/scenarios.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/autoscaling.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/capacity.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/topology.py",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/run_local_lab.py",
    f"{PACKAGE_RELATIVE}/scripts/validate_topology_and_resilience.py",
    f"{PACKAGE_RELATIVE}/scripts/analyze_capacity.py",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_60.py",
    f"{PACKAGE_RELATIVE}/tests/test_system_design_lab.py",
]
EXPECTED_FILES = PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 60 — System Design: Public/Private Topology, Rate Limiting, Autoscaling, Resilience and Capacity Review Lab Full Reference",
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
    "Python 3.12.12",
    "Terraform 1.17.2",
    "127.0.0.1",
    "ECS Fargate",
    "Vault",
    "Consul",
    "Boundary",
    "Nomad",
    "Packer",
    "WAF",
    "API Gateway",
    "429",
    "Retry-After",
    "target tracking",
    "step scaling",
    "RDS",
    "Hikari",
    "read replica",
    "failover",
    "DynamoDB",
    "GSI",
    "hot partition",
    "Kafka",
    "outbox lag",
    "timeout",
    "full jitter",
    "circuit breaker",
    "bulkhead",
    "backpressure",
    "graceful shutdown",
    "readiness",
    "canary",
    "blue-green",
    "rollback",
    "reference 46",
    "reference 56",
    "approval",
    "budget",
    "assumption-based",
    "zero cost",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 60 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 60\.(\d+) — ", doc, re.M)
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

    errors.extend(table_width_errors(doc, "doc 60"))
    return errors, len(sections), len(mermaid_blocks)


def validate_package_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    if not PACKAGE_ROOT.is_dir():
        return [f"system-design-lab package missing: {PACKAGE_ROOT}"]
    expected = {Path(path).relative_to(PACKAGE_RELATIVE).as_posix() for path in PACKAGE_FILES}
    actual: set[str] = set()
    for path in PACKAGE_ROOT.rglob("*"):
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache"} for part in relative_parts):
            errors.append(f"cache residue in system-design package: {path.relative_to(WORKSPACE_ROOT)}")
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
        errors.append(f"missing system-design-lab files: {missing}")
    if extra:
        errors.append(f"unexpected files in system-design-lab package: {extra}")
    return errors


def validate_configs_and_fixture() -> list[str]:
    errors: list[str] = []
    paths = {
        "contract": PACKAGE_ROOT / "config" / "topology-contract.json",
        "policy": PACKAGE_ROOT / "config" / "resilience-policy.json",
        "load": PACKAGE_ROOT / "config" / "load_scenarios.json",
        "checklist": PACKAGE_ROOT / "config" / "checklist.json",
        "fixture": PACKAGE_ROOT / "fixtures" / "capacity_review.json",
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

    contract = loaded["contract"]
    if contract.get("reference") != "60" or contract.get("schema_version") != 1:
        errors.append("topology contract must declare schema_version 1 and reference 60")
    if contract.get("cloud_actions") != "NOT EXECUTED":
        errors.append("topology contract must declare cloud_actions NOT EXECUTED")
    if contract.get("ecs", {}).get("launch_type") != "FARGATE":
        errors.append("topology contract must keep FARGATE launch type")
    if contract.get("ecs", {}).get("assign_public_ip") is not False:
        errors.append("topology contract must keep assign_public_ip false")
    if contract.get("rds", {}).get("publicly_accessible") is not False:
        errors.append("topology contract must keep RDS publicly_accessible false")

    policy = loaded["policy"]
    if policy.get("reference") != "60" or policy.get("cloud_actions") != "NOT EXECUTED":
        errors.append("resilience policy must declare reference 60 and cloud_actions NOT EXECUTED")
    if policy.get("local_lab", {}).get("bind_host") != "127.0.0.1":
        errors.append("resilience policy must bind the lab only to 127.0.0.1")
    actions = policy.get("production_actions", {})
    if not actions or not all(value == "NOT EXECUTED" for value in actions.values()):
        errors.append("every production/cloud action in resilience policy must be NOT EXECUTED")
    local_lab = policy["local_lab"]
    if local_lab.get("rate_limit", {}).get("response_status") != 429:
        errors.append("local rate limit must return 429")
    if local_lab.get("rate_limit", {}).get("body") != contract.get("edge", {}).get("waf_429_body"):
        errors.append("local 429 body must match the edge WAF 429 body contract")
    if local_lab.get("retry", {}).get("jitter") != "full":
        errors.append("local retry policy must use full jitter")
    if local_lab.get("autoscaling_sim", {}).get("aws_autoscaling_executed") != "NOT EXECUTED":
        errors.append("autoscaling simulator must declare AWS autoscaling NOT EXECUTED")

    load_config = loaded["load"]
    if load_config.get("reference") != "60" or load_config.get("local_only") is not True:
        errors.append("load scenarios must declare reference 60 and local_only true")
    if load_config.get("bind_host") != "127.0.0.1" or load_config.get("cloud_actions") != "NOT EXECUTED":
        errors.append("load scenarios must declare 127.0.0.1 and cloud_actions NOT EXECUTED")
    expected_scenarios = {
        "baseline",
        "rate_limit_burst",
        "timeout_retry_recovery",
        "downstream_timeout_bounded",
        "circuit_open_and_recovery",
        "bulkhead_saturation",
        "graceful_drain",
        "autoscaling_policy_simulation",
    }
    if set(load_config.get("scenarios", {})) != expected_scenarios:
        errors.append("load scenarios must define exactly the eight local lab scenarios")

    checklist = loaded["checklist"]
    items = checklist.get("items", [])
    areas = checklist.get("areas", [])
    if checklist.get("reference") != "60" or checklist.get("cloud_actions") != "NOT EXECUTED":
        errors.append("checklist must declare reference 60 and cloud_actions NOT EXECUTED")
    if len(items) != 16 or len(areas) != 11:
        errors.append(f"checklist must have 16 items across 11 areas, got {len(items)}/{len(areas)}")
    item_ids = [item.get("id") for item in items]
    if len(set(item_ids)) != len(item_ids):
        errors.append("checklist item IDs must be unique")
    if not all(item.get("area") in areas for item in items):
        errors.append("every checklist item must reference a declared area")
    if not all(item.get("cloud_status") == "NOT EXECUTED" for item in items):
        errors.append("every checklist item cloud_status must remain NOT EXECUTED")
    if not all("cloud_proof_required" in item for item in items):
        errors.append("every checklist item must record required cloud proof")

    fixture = loaded["fixture"]
    if fixture.get("reference") != "60" or fixture.get("cloud_actions") != "NOT EXECUTED":
        errors.append("capacity fixture must declare reference 60 and cloud_actions NOT EXECUTED")
    if "NOT A CLOUD BENCHMARK" not in str(fixture.get("status", "")):
        errors.append("capacity fixture must state NOT A CLOUD BENCHMARK")

    sys.path.insert(0, str(PACKAGE_ROOT / "src"))
    try:
        from system_design_lab.capacity import (
            calculate_dynamodb_capacity,
            calculate_kafka_lag_plan,
            calculate_rds_pool_budget,
        )
        from system_design_lab.scenarios import SCENARIO_RUNNERS
        from system_design_lab.autoscaling import simulate_autoscaling
    except Exception as error:
        errors.append(f"system_design_lab modules cannot be imported: {error}")
        return errors

    if set(load_config["scenarios"]) != set(SCENARIO_RUNNERS):
        errors.append("scenario config keys and registered scenario runners differ")
    rds = calculate_rds_pool_budget(**fixture["rds_review"])
    dynamo = calculate_dynamodb_capacity(**fixture["dynamodb_review"])
    kafka = calculate_kafka_lag_plan(**fixture["kafka_review"])
    if rds.per_service_max_pool != 9 or rds.configured_within_budget is not False:
        errors.append("RDS fixture calculation did not match expected 9 budget vs configured 10 warning")
    if dynamo.provisioned_rcu != 358 or dynamo.provisioned_wcu != 2286 or not dynamo.hot_partition_risk:
        errors.append("DynamoDB fixture calculation did not match expected 358/2286/hot-risk values")
    if kafka.effective_consumers != 6 or kafka.batches_to_drain_target_lag != 20:
        errors.append("Kafka fixture calculation did not match expected 6 consumers / 20 batches")
    sim = simulate_autoscaling(
        local_lab["autoscaling_sim"],
        load_config["scenarios"]["autoscaling_policy_simulation"]["samples"],
    )
    if (
        sim["final_desired"] != 1
        or not sim["within_bounds"]
        or sim["simulation_only"] is not True
        or sim["aws_autoscaling_executed"] != "NOT EXECUTED"
    ):
        errors.append("autoscaling simulation did not match bounded final desired 1 / NOT EXECUTED contract")
    return errors


def validate_lab_static_guardrails() -> list[str]:
    errors: list[str] = []

    def text(name: str) -> str:
        path = PACKAGE_ROOT / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    lab_server = text("src/system_design_lab/lab_server.py")
    for token in (
        '("127.0.0.1", 0)',
        "ThreadingHTTPServer",
        "request_queue_size",
        "/health/live",
        "/health/ready",
        "/v1/limited",
        "/v1/work",
        "/v1/resilient",
        "/metrics",
        "/drain",
        '"Retry-After"',
    ):
        if token not in lab_server:
            errors.append(f"lab_server.py missing local lab token: {token}")
    if "0.0.0.0" in lab_server:
        errors.append("lab_server.py must never reference 0.0.0.0")

    scenarios = text("src/system_design_lab/scenarios.py")
    for token in (
        "bind_host",
        "127.0.0.1",
        "cloud_actions",
        "NOT EXECUTED",
        "aws_autoscaling_executed",
        "kafka_broker_executed",
        "rate_limit_burst",
        "bulkhead_saturation",
        "graceful_drain",
        "simulate_autoscaling",
    ):
        if token not in scenarios:
            errors.append(f"scenarios.py missing local evidence contract: {token}")
    if "urlsplit(base_url + path)" not in scenarios or "parsed.hostname != \"127.0.0.1\"" not in scenarios:
        errors.append("scenarios.py must enforce 127.0.0.1-only HTTP requests")

    autoscaling = text("src/system_design_lab/autoscaling.py")
    for token in (
        "simulation_only",
        "aws_autoscaling_executed",
        "scale_in_blocked_in_flight",
        "scale_out_cooldown",
        "scale_in_cooldown",
    ):
        if token not in autoscaling:
            errors.append(f"autoscaling.py missing policy safety contract: {token}")

    capacity = text("src/system_design_lab/capacity.py")
    for token in (
        "calculate_rds_pool_budget",
        "calculate_dynamodb_capacity",
        "calculate_kafka_lag_plan",
        "provisioned_rcu",
        "provisioned_wcu",
        "hot_partition_risk",
        "Not a DynamoDB measurement",
        "no cloud API",
    ):
        if token not in capacity:
            errors.append(f"capacity.py missing assumption-based contract: {token}")

    topology = text("src/system_design_lab/topology.py")
    for token in (
        "run_topology_review",
        "cloud_actions",
        "NOT EXECUTED",
        "recorded_gaps",
        "GAP-RETRY-JITTER",
        "GAP-BULKHEAD",
        "GAP-RDS-POOL",
        "GAP-CIDR",
        "GAP-RDS-HA",
    ):
        if token not in topology:
            errors.append(f"topology.py missing static review contract: {token}")

    runner = text("scripts/run-local-validation.sh")
    for token in (
        "127.0.0.1",
        "run_local_lab.py",
        "validate_topology_and_resilience.py",
        "analyze_capacity.py",
        "verify_secrets_scan.py",
        "verify_terraform_structure.py",
        "verify_reference_60.py",
    ):
        if token not in runner:
            errors.append(f"run-local-validation.sh missing stage contract: {token}")

    scanner = text("scripts/scan_project.py")
    for token in ("FORBIDDEN_NAMES", "FORBIDDEN_SUFFIXES", "FORBIDDEN_PATTERNS", "SYSTEM DESIGN SLICE SCAN PASSED"):
        if token not in scanner:
            errors.append(f"scan_project.py missing scanner contract: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_60 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 60 |")
            and "60-SYSTEM_DESIGN_PUBLIC_PRIVATE_RATE_LIMITING_AUTOSCALING_RESILIENCE_LAB_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_60:
        errors.append("service map row 60 registry entry is missing")
    else:
        if "PLANNED" in row_60 or "NOT CREATED" in row_60:
            errors.append("service map row 60 still marks reference 60 as planned/not created")
        if "NOT EXECUTED" not in row_60:
            errors.append("service map row 60 must preserve honest NOT EXECUTED cloud status")
        if "LOCAL" not in row_60.upper():
            errors.append("service map row 60 must record local validation evidence")
    for row_number, filename in (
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
    if "reference **`61`**" not in map_text and "reference `61`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 61")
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
    errors.extend(validate_configs_and_fixture())
    errors.extend(validate_lab_static_guardrails())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 60 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, loopback-only 127.0.0.1 lab guardrails, "
        "config/fixture honesty, assumption-based capacity arithmetic, bounded autoscaling simulation, "
        "no cache/DB/log residue, turn record at end, map row 60/rows 59-51A preserved and pointer 61."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
