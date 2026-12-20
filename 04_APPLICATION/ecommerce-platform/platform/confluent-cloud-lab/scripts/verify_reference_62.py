#!/usr/bin/env python3
"""Offline validator for reference 62 Confluent Cloud lab documentation and package.

Checks exact full-file document sections against package files, required headings,
honest NOT EXECUTED disclosures, twelve numbered high-contrast Mermaid diagrams,
package hygiene, contract/Terraform/network/schema/identity/plan checks, deterministic
scenarios, static audit and gaps, service map row 62 and pointer 63 invariants. Never
calls a cloud API, Terraform binary, broker, Schema Registry, connector or secret store.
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
    "62-CONFLUENT_CLOUD_TOPICS_SCHEMAS_ACLS_PRIVATE_NETWORK_LAB_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab"

PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/config/checklist.json",
    f"{PACKAGE_RELATIVE}/config/cloud-lab-contract.json",
    f"{PACKAGE_RELATIVE}/config/connector-plan.json",
    f"{PACKAGE_RELATIVE}/config/identity-acl-plan.json",
    f"{PACKAGE_RELATIVE}/config/network-dns-plan.json",
    f"{PACKAGE_RELATIVE}/config/schema-gate-cases.json",
    f"{PACKAGE_RELATIVE}/config/teardown-plan.json",
    f"{PACKAGE_RELATIVE}/config/topic-plan.json",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/run_cloud_lab_plan.py",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/validate_cloud_contracts.py",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_62.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/__init__.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/approval.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/audit.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/cli.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/contracts.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/identity.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/network.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/paths.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/planner.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/scenarios.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/schema_gate.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/secrets.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/terraform_static.py",
    f"{PACKAGE_RELATIVE}/terraform/bootstrap/main.tf",
    f"{PACKAGE_RELATIVE}/terraform/bootstrap/outputs.tf",
    f"{PACKAGE_RELATIVE}/terraform/bootstrap/variables.tf",
    f"{PACKAGE_RELATIVE}/terraform/bootstrap/versions.tf",
    f"{PACKAGE_RELATIVE}/terraform/controlplane/main.tf",
    f"{PACKAGE_RELATIVE}/terraform/controlplane/outputs.tf",
    f"{PACKAGE_RELATIVE}/terraform/controlplane/versions.tf",
    f"{PACKAGE_RELATIVE}/tests/test_cloud_lab.py",
]
EXPECTED_FILES = PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 62 — Confluent Cloud Topics, Schemas, ACLs and Private Network Lab Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Approval-gated Confluent Cloud lab procedure (documented only, NOT EXECUTED)",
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
    "Confluent Cloud",
    "Schema Registry",
    "Kafka",
    "BACKWARD_TRANSITIVE",
    "21 subjects",
    "11 topics",
    "ACL",
    "service account",
    "PrivateLink",
    "peering",
    "DNS",
    "connector",
    "CLI",
    "Console",
    "reference `61`",
    "reference `63`",
    "approval",
    "budget",
    "teardown",
    "residual",
    "billing lag",
    "zero cost",
    "price",
    "ECS Fargate",
    "Vault",
    "Consul",
    "Boundary",
    "Nomad",
    "Packer",
    "not vendor benchmarks",
]
REQUIRED_MERMAID_COUNT = 12
EXPECTED_GAP_IDS = {
    "GAP-CONFLUENT-CLOUD-EXECUTION",
    "GAP-OFFICIAL-DOCS-TIER-PRICE-VERIFY",
    "GAP-PROVIDER-INIT-VALIDATE",
    "GAP-PRIVATENET-VERIFY",
    "GAP-RBAC-SCHEMA-VERIFY",
    "GAP-AUTOCREATE-CONTROL",
    "GAP-CONNECTOR-OPTIONAL",
    "GAP-KEY-ROTATION-OWNERSHIP",
    "GAP-BILLING-LAG-COST",
    "GAP-OPERATOR-REPLAY-POLICY",
}
EXPECTED_SCENARIOS = [
    "approval_gate",
    "topic_catalog",
    "schema_gate",
    "identity_acl",
    "private_network",
    "connectors_optional",
    "terraform_static_teardown",
    "secret_boundary",
    "cli_console_plan",
    "honesty_register",
    "platform_boundaries",
]


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 62 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 62\.(\d+) — ", doc, re.M)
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

    for marker in ("TO" + "DO", "FIX" + "ME", "HA" + "CK", "PLACE" + "HOLDER"):
        if marker in doc:
            errors.append(f"document contains forbidden marker: {marker}")
    for suppression in ("# no" + "qa", "# type: " + "ignore", "@Suppress" + "Warnings"):
        if suppression in doc:
            errors.append(f"document contains forbidden suppression: {suppression}")

    errors.extend(table_width_errors(doc, "doc 62"))
    return errors, len(sections), len(mermaid_blocks)


def validate_package_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    if not PACKAGE_ROOT.is_dir():
        return [f"confluent-cloud-lab package missing: {PACKAGE_ROOT}"]
    expected = {Path(path).relative_to(PACKAGE_RELATIVE).as_posix() for path in PACKAGE_FILES}
    actual: set[str] = set()
    forbidden_names = {
        "terraform.tfstate",
        "terraform.tfplan",
        "backend.hcl",
        "terraform.tfvars",
        "terraform.tfvars.json",
        ".terraform.lock.hcl",
    }
    for path in PACKAGE_ROOT.rglob("*"):
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"} for part in relative_parts):
            errors.append(f"cache/residue directory in cloud lab package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(PACKAGE_ROOT).as_posix()
        actual.add(relative)
        if path.suffix in {".sqlite", ".sqlite3", ".db", ".log", ".pyc", ".pyo"} or path.name.endswith(
            (".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm")
        ):
            errors.append(f"database/log/cache residue in package: {relative}")
        if path.name in forbidden_names or path.suffix in {".tfstate", ".tfplan", ".tfvars"}:
            errors.append(f"state/plan/tfvars/backend residue in package: {relative}")
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"missing confluent-cloud-lab files: {missing}")
    if extra:
        errors.append(f"unexpected files in confluent-cloud-lab package: {extra}")
    return errors


def validate_configs_and_models() -> list[str]:
    errors: list[str] = []
    sys.path.insert(0, str(PACKAGE_ROOT / "src"))
    try:
        from confluent_cloud_lab.audit import run_static_audit
        from confluent_cloud_lab.contracts import load_config, validate_configs
        from confluent_cloud_lab.identity import evaluate_identity
        from confluent_cloud_lab.network import network_static_errors
        from confluent_cloud_lab.planner import build_plan, validate_plan
        from confluent_cloud_lab.scenarios import run_all_scenarios
        from confluent_cloud_lab.schema_gate import evaluate_schema_gate
        from confluent_cloud_lab.secrets import scan_project
        from confluent_cloud_lab.terraform_static import static_terraform_errors
    except Exception as error:
        return [f"confluent_cloud_lab modules cannot be imported: {error}"]

    config = load_config()
    if validate_configs(config):
        errors.append(f"contract validation errors: {validate_configs(config)[:3]}")
    if static_terraform_errors():
        errors.append(f"static Terraform errors: {static_terraform_errors()[:3]}")
    if network_static_errors(config):
        errors.append(f"network static errors: {network_static_errors(config)[:3]}")

    plan = build_plan(config)
    plan_errors = validate_plan(config, plan)
    if plan_errors or plan.get("executed") is not False or plan.get("cloudActions") != "NOT EXECUTED":
        errors.append(f"plan-only validation failed: {plan_errors[:3]}")
    if plan.get("consoleNavigationPath") != [
        "Environments", "Cluster", "Topics", "Messages", "Schema",
        "Consumers", "ACLs", "Connectors", "Networking", "Billing",
    ]:
        errors.append("10-stage Console navigation path mismatch in plan")

    schema = evaluate_schema_gate(config)
    if (
        schema.get("subjectsRegistered") != 21
        or schema.get("compatibleCount") != 3
        or schema.get("breakingCount") != 5
        or schema.get("errors")
        or schema.get("cloudActions") != "NOT EXECUTED"
    ):
        errors.append(f"schema gate did not pass 21 subjects and 3/5 cases: {schema.get('errors')}")

    identity = evaluate_identity(config)
    if (
        identity.get("serviceAccountCount") != 9
        or identity.get("aclRowCount") != 63
        or identity.get("checksPassed") != 99
        or identity.get("checksTotal") != 99
        or identity.get("errors")
        or identity.get("cloudActions") != "NOT EXECUTED"
    ):
        errors.append(
            f"identity simulation expected 9 accounts/63 ACLs/99 checks, got "
            f"{identity.get('serviceAccountCount')}/{identity.get('aclRowCount')}/"
            f"{identity.get('checksPassed')}/{identity.get('checksTotal')}"
        )

    audit = run_static_audit(config)
    if (
        audit.get("status") != "PASSED"
        or audit.get("checkCount") != 11
        or audit.get("passedCount") != 11
        or audit.get("executed") is not False
        or audit.get("cloudActions") != "NOT EXECUTED"
    ):
        errors.append(
            f"static audit must pass 11/11 with NOT EXECUTED status, got "
            f"{audit.get('passedCount')}/{audit.get('checkCount')}"
        )
    gap_ids = {gap.get("id") for gap in audit.get("recordedGaps", [])}
    if gap_ids != EXPECTED_GAP_IDS:
        errors.append(f"recorded gap IDs differ from expected set: {sorted(gap_ids)}")
    if not all(
        "NOT" in str(gap.get("status")) or "RECORDED" in str(gap.get("status"))
        for gap in audit.get("recordedGaps", [])
    ):
        errors.append("every recorded gap must keep an honest NOT EXECUTED or RECORDED status")

    scenario_result = run_all_scenarios(config)
    scenario_names = [item.get("name") for item in scenario_result.get("scenarios", [])]
    if (
        scenario_result.get("status") != "PASSED"
        or scenario_result.get("scenarioCount") != 11
        or scenario_result.get("checksPassed") != 88
        or scenario_result.get("checksTotal") != 88
        or scenario_result.get("executed") is not False
        or scenario_result.get("cloudActions") != "NOT EXECUTED"
        or scenario_names != EXPECTED_SCENARIOS
    ):
        errors.append(
            "deterministic scenarios must pass 11/11 and 88/88 checks with NOT EXECUTED status"
        )

    findings, scanned = scan_project([PACKAGE_ROOT])
    if findings or scanned < 30:
        errors.append(f"secret/marker/residue scan failed or scanned too few files: {scanned} {findings[:2]}")

    items = [item for area in config.checklist.get("areas", []) for item in area.get("items", [])]
    if len(items) != 18 or not all(
        str(item.get("cloudEvidence", "")).startswith("NOT EXECUTED") for item in items
    ):
        errors.append("checklist must contain 18 items with NOT EXECUTED cloud evidence")
    if len({area.get("area") for area in config.checklist.get("areas", [])}) != 12:
        errors.append("checklist must cover 12 areas")
    return errors


def validate_guardrail_wiring() -> list[str]:
    errors: list[str] = []
    expected_tokens = {
        "src/confluent_cloud_lab/scenarios.py": (
            "run_all_scenarios", "NOT EXECUTED", "scenario_approval_gate",
            "scenario_schema_gate", "scenario_network", "scenario_connectors",
            "scenario_terraform_and_teardown", "scenario_secret_boundary_and_scan",
        ),
        "src/confluent_cloud_lab/audit.py": (
            "run_static_audit", "recordedGaps", "NOT EXECUTED",
        ),
        "src/confluent_cloud_lab/planner.py": (
            "build_plan", "validate_plan", "CONSOLE_NAVIGATION", "NOT EXECUTED",
        ),
        "scripts/run-local-validation.sh": (
            "PYTHONDONTWRITEBYTECODE=1", "terraform fmt -check -recursive",
            "scan_project.py", "validate_cloud_contracts.py",
            "run_cloud_lab_plan.py", "verify_reference_62.py",
        ),
        "scripts/run_cloud_lab_plan.py": (
            "run_all_scenarios", "run_static_audit", "NOT EXECUTED",
        ),
        "scripts/validate_cloud_contracts.py": (
            "static_terraform_errors", "evaluate_schema_gate", "evaluate_identity",
        ),
    }
    for relative, tokens in expected_tokens.items():
        path = PACKAGE_ROOT / relative
        body = path.read_text(encoding="utf-8") if path.is_file() else ""
        for token in tokens:
            if token not in body:
                errors.append(f"{relative} missing expected wiring: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_62 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 62 |")
            and "62-CONFLUENT_CLOUD_TOPICS_SCHEMAS_ACLS_PRIVATE_NETWORK_LAB_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_62:
        errors.append("service map row 62 registry entry is missing")
    else:
        if "PLANNED" in row_62 or "NOT CREATED" in row_62:
            errors.append("service map row 62 still marks reference 62 as planned/not created")
        if "NOT EXECUTED" not in row_62:
            errors.append("service map row 62 must preserve honest NOT EXECUTED cloud status")
        if "LOCAL" not in row_62.upper():
            errors.append("service map row 62 must record local validation evidence")
    for row_number, filename in (
        ("61", "61-CONFLUENT_DATA_STREAMING_TOPICS_SCHEMAS_EVENTS_COMPARISON_HANDS_ON_FULL_REFERENCE.md"),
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
    if "reference **`63`**" not in map_text and "reference `63`" not in map_text:
        errors.append("service map does not advance the next numbered move pointer to reference 63")
    if "reference `62`" not in map_text and "reference **`62`**" not in map_text:
        errors.append("service map history must preserve reference 62 mention for reference 61 verifier compatibility")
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
    errors.extend(validate_configs_and_models())
    errors.extend(validate_guardrail_wiring())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 62 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered high-contrast Mermaid diagrams, "
        "Terraform/schema/identity/network/connector/plan/teardown guardrails, "
        "11 scenarios 88/88 checks, 11/11 audit, 10 honest gaps, map row 62 and pointer 63."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
