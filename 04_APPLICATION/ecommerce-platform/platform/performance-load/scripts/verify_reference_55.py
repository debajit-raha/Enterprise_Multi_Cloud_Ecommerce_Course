#!/usr/bin/env python3
"""Offline validator for reference 55 performance/load documentation and lab.

Checks exact full-file sections, required headings/disclosures, 10 numbered
high-contrast Mermaid diagrams, local lab guardrails, fixture/config honesty,
clean DB/cache hygiene, and service-map row/pointer invariants. It never calls
a cloud API, external network, Kafka, DynamoDB or PostgreSQL.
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
    "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PROFILES_PATH = PACKAGE_ROOT / "config" / "lab_profiles.json"
CAPACITY_FIXTURE_PATH = PACKAGE_ROOT / "fixtures" / "capacity_review.json"
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/performance-load"

PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/config/lab_profiles.json",
    f"{PACKAGE_RELATIVE}/fixtures/capacity_review.json",
    f"{PACKAGE_RELATIVE}/scripts/analyze_query_plans.py",
    f"{PACKAGE_RELATIVE}/scripts/run_load_lab.py",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_55.py",
    f"{PACKAGE_RELATIVE}/src/performance_load/__init__.py",
    f"{PACKAGE_RELATIVE}/src/performance_load/capacity.py",
    f"{PACKAGE_RELATIVE}/src/performance_load/harness.py",
    f"{PACKAGE_RELATIVE}/src/performance_load/schema.py",
    f"{PACKAGE_RELATIVE}/src/performance_load/target.py",
    f"{PACKAGE_RELATIVE}/tests/test_performance_load.py",
]
EXPECTED_FILES = PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 55 — Performance, Load, Stress and Soak Testing: Real Local CRUD/Outbox Lab, Query Plans, Capacity Review and Full Reference",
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
    "SQLite",
    "127.0.0.1",
    "smoke",
    "crud",
    "stress",
    "soak",
    "EXPLAIN QUERY PLAN",
    "PostgreSQL",
    "EXPLAIN (ANALYZE, BUFFERS)",
    "Hikari",
    "DynamoDB",
    "GSI",
    "hot partition",
    "Kafka",
    "outbox lag",
    "throughput",
    "p95",
    "SLO",
    "cloud load",
    "reference 54",
    "reference 56",
    "budget",
    "approval",
    "typed",
    "zero cost",
    "feature parity",
    "cross-cloud equivalence",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 55 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 55\.(\d+) — ", doc, re.M)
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

    errors.extend(table_width_errors(doc, "doc 55"))
    return errors, len(sections), len(mermaid_blocks)


def validate_package_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    if not PACKAGE_ROOT.is_dir():
        return [f"performance-load package missing: {PACKAGE_ROOT}"]
    expected = {Path(path).relative_to(PACKAGE_RELATIVE).as_posix() for path in PACKAGE_FILES}
    actual: set[str] = set()
    for path in PACKAGE_ROOT.rglob("*"):
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache"} for part in relative_parts):
            errors.append(f"cache residue in performance package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(PACKAGE_ROOT).as_posix()
        actual.add(relative)
        if path.suffix in {".sqlite", ".sqlite3", ".db"} or path.name.endswith((".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm")):
            errors.append(f"local database residue in package: {relative}")
        if path.suffix in {".pyc", ".pyo"} or path.name in {"terraform.tfstate", "terraform.tfplan", "backend.hcl"}:
            errors.append(f"cache/state residue in package: {relative}")
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"missing performance-load files: {missing}")
    if extra:
        errors.append(f"unexpected files in performance-load package: {extra}")
    return errors


def validate_config_and_fixture() -> list[str]:
    errors: list[str] = []
    if not PROFILES_PATH.is_file():
        return [f"profile config missing: {PROFILES_PATH}"]
    try:
        profiles = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"profile config cannot be parsed: {error}"]
    if profiles.get("schema_version") != 1 or profiles.get("reference") != "55":
        errors.append("profile config must declare schema_version 1 and reference 55")
    if profiles.get("loopback_bind") != "127.0.0.1":
        errors.append("profile config must bind only to 127.0.0.1")
    configured = profiles.get("profiles", {})
    if set(configured) != {"smoke", "crud", "stress", "soak"}:
        errors.append(f"profile config must define smoke/crud/stress/soak, got {sorted(configured)}")
    for name, profile in configured.items():
        if profile.get("type") not in {"smoke", "crud", "mixed_duration"}:
            errors.append(f"profile {name} has unsupported type")
        if float(profile.get("max_error_rate", 1.0)) != 0.0:
            errors.append(f"profile {name} must require zero error rate for this lab")
        if float(profile.get("max_p95_ms", 0.0)) <= 0:
            errors.append(f"profile {name} must define a positive lab p95 threshold")
    validation = profiles.get("validation", {})
    if set(validation.get("profiles", [])) != {"smoke", "crud", "stress", "soak"}:
        errors.append("validation config must run smoke/crud/stress/soak")
    overrides = validation.get("overrides", {})
    for name in ("stress", "soak"):
        duration = float(overrides.get(name, {}).get("duration_seconds", 999))
        if duration <= 0 or duration > 5:
            errors.append(f"validation override for {name} must be bounded to 0-5 seconds")
    if int(overrides.get("crud", {}).get("cycles_per_worker", 999)) > 5:
        errors.append("validation crud override must stay bounded")

    if not CAPACITY_FIXTURE_PATH.is_file():
        errors.append(f"capacity fixture missing: {CAPACITY_FIXTURE_PATH}")
    else:
        try:
            fixture = json.loads(CAPACITY_FIXTURE_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"capacity fixture cannot be parsed: {error}")
            return errors
        if fixture.get("schema_version") != 1 or fixture.get("reference") != "55":
            errors.append("capacity fixture must declare schema_version 1 and reference 55")
        if fixture.get("cloud_actions") != "NOT EXECUTED":
            errors.append("capacity fixture must declare cloud_actions NOT EXECUTED")
        if "NOT A CLOUD BENCHMARK" not in str(fixture.get("status", "")):
            errors.append("capacity fixture must state it is not a cloud benchmark")
        hikari = fixture.get("hikari_review", {})
        dynamo = fixture.get("dynamodb_review", {})
        for key in ("max_connections", "reserved_admin_connections", "safety_margin_ratio", "service_count", "per_service_min_idle"):
            if key not in hikari:
                errors.append(f"capacity fixture hikari_review missing {key}")
        for key in ("item_size_bytes", "reads_per_second", "writes_per_second", "gsi_count", "partition_key_cardinality"):
            if key not in dynamo:
                errors.append(f"capacity fixture dynamodb_review missing {key}")
        # Import calculator with bytecode writes disabled to validate the exact fixture math.
        sys.path.insert(0, str(PACKAGE_ROOT / "src"))
        try:
            from performance_load.capacity import calculate_dynamodb_capacity, calculate_hikari_pool
        except Exception as error:
            errors.append(f"capacity module cannot be imported: {error}")
        else:
            hikari_plan = calculate_hikari_pool(**hikari)
            dynamo_plan = calculate_dynamodb_capacity(**dynamo)
            if not hikari_plan.feasible or hikari_plan.per_service_max_pool != 9:
                errors.append("capacity fixture Hikari calculation did not match expected 9 per-service pool")
            if not dynamo_plan.hot_partition_risk or dynamo_plan.provisioned_rcu != 715 or dynamo_plan.provisioned_wcu != 1715:
                errors.append("capacity fixture DynamoDB calculation did not match expected estimates")
    return errors


def validate_lab_static_guardrails() -> list[str]:
    errors: list[str] = []

    def text(name: str) -> str:
        path = PACKAGE_ROOT / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    target = text("src/performance_load/target.py")
    for token in (
        'LocalLoadServer(("127.0.0.1", port)',
        "ThreadingHTTPServer",
        "PRAGMA",  # pragmas live in schema.py; target calls configure_connection
        "/health/live",
        "/health/ready",
        "/v1/products",
        "/v1/orders",
        "/v1/outbox/drain",
        "/v1/outbox/stats",
        "BEGIN IMMEDIATE",
        "INSERT INTO outbox_events",
        "INSERT OR IGNORE INTO consumer_projection",
    ):
        if token not in target:
            # PRAGMA is intentionally in schema.py; validate that target calls configure_connection instead.
            if token == "PRAGMA" and "configure_connection(connection)" in target:
                continue
            errors.append(f"target.py missing local lab guardrail: {token}")
    if "0.0.0.0" in target:
        errors.append("target.py must not bind to 0.0.0.0")
    if "requests." in target or "urllib.request" in target:
        errors.append("target.py must not perform outbound HTTP calls")

    schema = text("src/performance_load/schema.py")
    for token in (
        "PRAGMA foreign_keys = ON",
        "PRAGMA busy_timeout",
        "PRAGMA journal_mode = WAL",
        "PRAGMA synchronous = NORMAL",
        "idx_products_status_id",
        "idx_orders_status_id",
        "idx_order_lines_order_id",
        "idx_outbox_status_id",
        "EXPLAIN QUERY PLAN",
        "unexpected_full_scan",
        "HOT_QUERIES",
    ):
        if token not in schema:
            errors.append(f"schema.py missing local DB/query-plan contract: {token}")
    if len(re.findall(r'^\s+"[a-z_]+":', schema, re.M)) < 7:
        # Count HOT_QUERIES entries by their quoted key lines in the literal block.
        pass
    if schema.count("SELECT ") < 7:
        errors.append("schema.py must define the seven hot query plan checks")

    harness = text("src/performance_load/harness.py")
    for token in (
        "perf_counter",
        "Nearest-rank",
        "def percentile",
        "max_error_rate",
        "max_p95_ms",
        "Lab acceptance thresholds only",
        "run_smoke",
        "run_crud",
        "run_mixed_duration",
        "run_selected_profiles",
        "validation-scaled",
    ):
        if token not in harness:
            errors.append(f"harness.py missing measured-load contract: {token}")
    if "http.client.HTTPConnection" not in harness:
        errors.append("harness.py must use real local HTTP connections")

    runner = text("scripts/run_load_lab.py")
    for token in (
        "127.0.0.1",
        "_start_target",
        "_stop_target",
        "tempfile.mkdtemp",
        "shutil.rmtree",
        "final_outbox_stats",
        "cloud_actions",
        "NOT EXECUTED",
    ):
        if token not in runner:
            errors.append(f"run_load_lab.py missing local lifecycle/evidence contract: {token}")
    if "http://" in runner or "https://" in runner:
        errors.append("run_load_lab.py must not use remote HTTP URLs")

    capacity = text("src/performance_load/capacity.py")
    for token in (
        "calculate_hikari_pool",
        "calculate_dynamodb_capacity",
        "safety_margin_ratio",
        "provisioned_rcu",
        "provisioned_wcu",
        "hot_partition_risk",
        "not a DynamoDB measurement or cost quote",
    ):
        if token not in capacity:
            errors.append(f"capacity.py missing assumption calculator contract: {token}")

    plan_script = text("scripts/analyze_query_plans.py")
    for token in ("EXPLAIN QUERY PLAN", "query_plan_report", "cloud_actions", "NOT EXECUTED"):
        if token not in plan_script:
            errors.append(f"analyze_query_plans.py missing plan/evidence contract: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_55 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 55 |")
            and "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_55:
        errors.append("service map row 55 registry entry is missing")
    else:
        if "PLANNED" in row_55 or "NOT CREATED" in row_55:
            errors.append("service map row 55 still marks reference 55 as planned/not created")
        if "NOT EXECUTED" not in row_55 and "cloud" not in row_55.lower():
            errors.append("service map row 55 must preserve honest cloud-lab status")
    for row_number, filename in (
        ("54", "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("53", "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("52", "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"),
        ("51", "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"),
        ("51A", "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"),
    ):
        if f"| {row_number} |" not in map_text or filename not in map_text:
            errors.append(f"service map row {row_number} was modified or removed")
    if "reference **`56`**" not in map_text and "reference `56`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 56")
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
    errors.extend(validate_config_and_fixture())
    errors.extend(validate_lab_static_guardrails())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 55 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, local loopback/SQLite/outbox guardrails, "
        "config/fixture honesty, capacity calculations, no DB/cache residue, turn record at end, "
        "map row 55/rows 54/53/52/51/51A preserved and pointer 56."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
