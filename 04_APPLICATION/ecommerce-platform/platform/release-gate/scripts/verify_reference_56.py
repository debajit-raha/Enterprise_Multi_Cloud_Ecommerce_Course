#!/usr/bin/env python3
"""Offline validator for reference 56 release/deployment report gate.

Checks exact full-file sections, required headings/disclosures, 10 numbered
high-contrast Mermaid diagrams, policy/fixture/workflow/deploy guardrails,
clean cache/evidence residue and service-map row/pointer invariants. It never
calls a cloud API, executes a workflow or deploys/rolls back anything.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
APP_ROOT = PACKAGE_ROOT.parents[1]
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
POLICY_PATH = PACKAGE_ROOT / "config" / "release_gate_policy.json"
PASS_FIXTURE_PATH = PACKAGE_ROOT / "fixtures" / "complete_pass_bundle.json"
BLOCKED_FIXTURE_PATH = PACKAGE_ROOT / "fixtures" / "local_readiness_bundle.json"
WORKFLOWS_DIR = APP_ROOT / ".github" / "workflows"
PKG_REL = "04_APPLICATION/ecommerce-platform/platform/release-gate"
APP_REL = "04_APPLICATION/ecommerce-platform"

EXPECTED_FILES = [
    f"{APP_REL}/.github/workflows/ci.yml",
    f"{APP_REL}/.github/workflows/release-deploy.yml",
    f"{PKG_REL}/.gitignore",
    f"{PKG_REL}/README.md",
    f"{PKG_REL}/config/release_gate_policy.json",
    f"{PKG_REL}/fixtures/complete_pass_bundle.json",
    f"{PKG_REL}/fixtures/local_readiness_bundle.json",
    f"{PKG_REL}/scripts/deploy_release.py",
    f"{PKG_REL}/scripts/generate_deployment_report.py",
    f"{PKG_REL}/scripts/run_and_record.py",
    f"{PKG_REL}/scripts/run-local-validation.sh",
    f"{PKG_REL}/scripts/scan_project.py",
    f"{PKG_REL}/scripts/validate_workflows.py",
    f"{PKG_REL}/scripts/verify_post_deploy.py",
    f"{PKG_REL}/scripts/verify_promotion.py",
    f"{PKG_REL}/scripts/verify_reference_56.py",
    f"{PKG_REL}/src/release_gate/__init__.py",
    f"{PKG_REL}/src/release_gate/gate.py",
    f"{PKG_REL}/src/release_gate/promotion.py",
    f"{PKG_REL}/src/release_gate/workflow_audit.py",
    f"{PKG_REL}/tests/test_release_gate.py",
]

REQUIRED_HEADINGS = [
    "# 56 — Release/Deployment Report Gate and Final Audit: Evidence Policy, CI/CD Guardrails, Immutable Digest Promotion and Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud-only deployment/release procedure (documented only, NOT EXECUTED)",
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
    "D-052",
    "GitHub Actions",
    "OIDC",
    "manual environment approval",
    "immutable",
    "digest",
    "rollback",
    "deployment smoke",
    "teardown",
    "residual",
    "coverage",
    "100%",
    "business/security decision",
    "documented exceptions",
    "OpenAPI",
    "AsyncAPI",
    "JSON Schema",
    "chaos",
    "black-box",
    "load/SLO",
    "PQC",
    "multicloud",
    "Terraform fmt/validate/test/plan",
    "security",
    "policy",
    "PASS",
    "FAIL",
    "SKIPPED",
    "NOT_EXECUTED",
    "human approval",
    "APPROVED",
    "RELEASED",
    "zero cost",
    "feature parity",
    "cross-cloud equivalence",
    "reference 55",
    "reference 57",
    "budget",
    "approval",
    "typed",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 56 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
        errors.append(f"expected {len(EXPECTED_FILES)} exact file sections, found {len(sections)}")

    mermaid_blocks = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    diagram_headings = re.findall(r"^### Diagram 56\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, {len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != REQUIRED_MERMAID_COUNT:
        errors.append(f"expected {REQUIRED_MERMAID_COUNT} Mermaid diagrams, found {len(mermaid_blocks)}")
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
    errors.extend(table_width_errors(doc, "doc 56"))
    return errors, len(sections), len(mermaid_blocks)


def validate_package_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    expected_workspace = {relative for relative in EXPECTED_FILES}
    actual_workspace: set[str] = set()
    # Validate package tree exactly (includes .gitignore/README/config/fixtures/scripts/src/tests).
    pkg_expected = {path[len(PKG_REL) + 1:] for path in EXPECTED_FILES if path.startswith(PKG_REL + "/")}
    for path in PACKAGE_ROOT.rglob("*"):
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache"} for part in relative_parts):
            errors.append(f"cache residue in release-gate package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if relative_parts and relative_parts[0] == "release-evidence":
            errors.append(f"release-evidence residue in package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(PACKAGE_ROOT).as_posix()
        actual_workspace.add(f"{PKG_REL}/{relative}")
        if path.suffix in {".pyc", ".pyo", ".sqlite", ".sqlite3", ".db", ".log"}:
            errors.append(f"cache/db/log residue in package: {relative}")
        if path.name in {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan"}:
            errors.append(f"state/secret residue in package: {relative}")
    extra = sorted(actual_workspace - {f"{PKG_REL}/{item}" for item in pkg_expected})
    missing = sorted({f"{PKG_REL}/{item}" for item in pkg_expected} - actual_workspace)
    if missing:
        errors.append(f"missing release-gate files: {missing}")
    if extra:
        errors.append(f"unexpected files in release-gate package: {extra}")
    for workflow_relative in (
        f"{APP_REL}/.github/workflows/ci.yml",
        f"{APP_REL}/.github/workflows/release-deploy.yml",
    ):
        if not (WORKSPACE_ROOT / workflow_relative).is_file():
            errors.append(f"missing workflow: {workflow_relative}")
    if len(actual_workspace) + 2 != len(expected_workspace):
        # Exact file-set check is completed by doc section matching; this catches count drift early.
        errors.append("workflow/package file count does not match expected documented file set")
    return errors


def validate_policy_and_fixtures() -> list[str]:
    errors: list[str] = []
    try:
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"release gate policy cannot be parsed: {error}"]
    if policy.get("schema_version") != 1 or policy.get("reference") != "56":
        errors.append("policy must declare schema_version 1 and reference 56")
    mandatory = policy.get("mandatory_categories", [])
    if len(mandatory) != 19 or len(set(mandatory)) != 19:
        errors.append("policy must define exactly 19 unique mandatory categories")
    pre = policy.get("pre_deploy_categories", [])
    post = policy.get("post_deploy_categories", [])
    if set(pre) | set(post) != set(mandatory) or set(pre) & set(post):
        errors.append("policy pre/post categories must partition mandatory categories")
    for category in (
        "format_static_analysis",
        "compile_unit_component",
        "coverage",
        "integration",
        "contract_schema_compatibility",
        "full_http_flow",
        "edge",
        "security_idor_auth",
        "chaos_failure_injection",
        "black_box",
        "load_slo",
        "pqc_label_evidence",
        "multicloud_portability",
        "iac_fmt_validate_test_plan",
        "security_policy_scans",
        "immutable_image_digest_promotion",
        "deployment_smoke",
        "teardown_residual",
        "rollback_evidence",
    ):
        if category not in mandatory:
            errors.append(f"policy missing mandatory category: {category}")
    if policy.get("coverage", {}).get("target_percent") != 100.0:
        errors.append("policy coverage target must be 100.0")
    if policy.get("required_false_claims") != [
        "zero_cost_claimed",
        "feature_parity_claimed",
        "cross_cloud_equivalence_claimed",
        "end_to_end_quantum_safe_claimed",
    ]:
        errors.append("policy required_false_claims mismatch")
    workflow_policy = policy.get("workflow_policy", {})
    if workflow_policy.get("required_workflows") != ["ci.yml", "release-deploy.yml"]:
        errors.append("policy must require ci.yml and release-deploy.yml")
    if workflow_policy.get("pinned_action_pattern") != "^[^@]+@[0-9a-f]{40}$":
        errors.append("policy must require 40-hex commit SHA action pins")
    for token in (
        "workflow_dispatch",
        "id-token: write",
        "environment:",
        "aws-actions/configure-aws-credentials@",
        "role-to-assume",
        "generate_deployment_report.py",
        "verify_promotion.py",
        "deploy_release.py",
        "verify_post_deploy.py",
        "upload-artifact@",
        "download-artifact@",
    ):
        if token not in workflow_policy.get("release_workflow_required_tokens", []):
            errors.append(f"policy missing required release workflow token: {token}")

    try:
        pass_bundle = json.loads(PASS_FIXTURE_PATH.read_text(encoding="utf-8"))
        blocked_bundle = json.loads(BLOCKED_FIXTURE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f"fixture cannot be parsed: {error}")
        return errors
    if pass_bundle.get("reference") != "56" or pass_bundle.get("schema_version") != 1:
        errors.append("complete_pass_bundle must declare reference 56/schema 1")
    if pass_bundle.get("evidence_kind") != "synthetic_test_fixture":
        errors.append("complete_pass_bundle must be explicitly marked synthetic_test_fixture")
    if [check.get("category") for check in pass_bundle.get("checks", [])] != mandatory:
        errors.append("complete_pass_bundle checks must match mandatory category order")
    if any(check.get("status") != "PASS" for check in pass_bundle.get("checks", [])):
        errors.append("complete_pass_bundle all checks must be PASS for gate-contract self-test")
    release = pass_bundle.get("release", {})
    for claim in policy.get("required_false_claims", []):
        if release.get(claim) is not False:
            errors.append(f"complete_pass_bundle release.{claim} must be false")
    if blocked_bundle.get("reference") != "56" or blocked_bundle.get("evidence_kind") != "local_readiness_audit":
        errors.append("local_readiness_bundle must declare reference 56 and evidence_kind local_readiness_audit")
    if [check.get("category") for check in blocked_bundle.get("checks", [])] != mandatory:
        errors.append("local_readiness_bundle checks must match mandatory category order")
    if any(check.get("status") != "NOT_EXECUTED" for check in blocked_bundle.get("checks", [])):
        errors.append("local_readiness_bundle checks must honestly be NOT_EXECUTED")
    return errors


def validate_workflow_and_helper_static_guardrails() -> list[str]:
    errors: list[str] = []
    sys.path.insert(0, str(PACKAGE_ROOT / "src"))
    try:
        from release_gate.workflow_audit import audit_workflows
    except Exception as error:
        errors.append(f"workflow_audit cannot be imported: {error}")
    else:
        audit = audit_workflows(WORKFLOWS_DIR)
        if not audit.get("passed"):
            errors.append(f"workflow audit failed: {audit.get('errors')}")
    workflow_text = ""
    for name in ("ci.yml", "release-deploy.yml"):
        path = WORKFLOWS_DIR / name
        if path.is_file():
            workflow_text += path.read_text(encoding="utf-8") + "\n"
    for token in (
        "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
        "actions/setup-java@d1374f8ac74474200d16ef8ecee22c7ae7a51880",
        "actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1",
        "aws-actions/configure-aws-credentials@8df5847569e6427dd6c4fb1cf565c83acfa8afa7",
        "id-token: write",
        "environment:",
        "workflow_dispatch",
        "role-to-assume",
        "verify_post_deploy.py",
        "deploy_release.py",
        "verify_promotion.py",
        "generate_deployment_report.py",
        "if: failure()",
        "release-evidence",
    ):
        if token not in workflow_text:
            errors.append(f"workflows missing required reference 56 token: {token}")
    release_text = (WORKFLOWS_DIR / "release-deploy.yml").read_text(encoding="utf-8") if (WORKFLOWS_DIR / "release-deploy.yml").is_file() else ""
    for forbidden in ("AWS_ACCESS_KEY" + "_ID", "AWS_SECRET_ACCESS" + "_KEY", "AWS_SESSION" + "_TOKEN", "pull_request" + "_target", "permissions: write" + "-all"):
        if forbidden in workflow_text:
            errors.append(f"workflows contain forbidden static/unsafe token: {forbidden}")
    if "workflow_dispatch:" not in release_text:
        errors.append("release-deploy.yml must be manual workflow_dispatch")
    if "pull_request:" in release_text and "workflow_dispatch:" not in release_text:
        errors.append("release-deploy.yml trigger invalid")

    def text(relative: str) -> str:
        path = PACKAGE_ROOT / relative
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    gate = text("src/release_gate/gate.py")
    for token in (
        "deployment_blocked",
        "human_approval_required",
        "NOT_APPROVED_BY_GATE",
        "evidence_kind",
        "synthetic_test_fixture",
        "allow_test_fixture",
        "coverage",
        "documented_exceptions",
        "immutable_image_digest_promotion",
        "rollback_evidence",
        "teardown_residual",
        "deployment_smoke",
        "zero_cost_claimed",
        "end_to_end_quantum_safe_claim",
        "workflow_audit",
    ):
        if token not in gate:
            errors.append(f"gate.py missing contract token: {token}")
    for forbidden in ("\"release_approval\": \"APPROVED_BY_GATE\"", "status = \"APPROVED\"", "status = \"RELEASED\"", "boto3", "requests"):
        if forbidden in gate:
            errors.append(f"gate.py contains forbidden claim/client token: {forbidden}")
    promotion = text("src/release_gate/promotion.py")
    for token in ("verify_promotion", "test_fixture_mode", "source_bundle_digest", "pipeline_executed", "gate_result"):
        if token not in promotion:
            errors.append(f"promotion.py missing guardrail: {token}")
    workflow_audit = text("src/release_gate/workflow_audit.py")
    for token in ("pinned", "id-token", "role-to-assume", "environment", "aws-actions/configure-aws-credentials", "rollback", "PyYAML"):
        if token not in workflow_audit:
            errors.append(f"workflow_audit.py missing policy check: {token}")
    deploy = text("scripts/deploy_release.py")
    for token in (
        "RELEASE_APPROVED",
        "RELEASE_ROLLBACK_APPROVED",
        "get-caller-identity",
        "register-task-definition",
        "update-service",
        "wait",
        "services-stable",
        "deploymentCircuitBreaker",
        "rollback",
        "deployment-evidence.json",
        "rollback-evidence.json",
        "NOT_EXECUTED_BY_PLAN",
    ):
        if token not in deploy:
            errors.append(f"deploy_release.py missing guarded deploy/rollback token: {token}")
    if "boto3" in deploy:
        errors.append("deploy_release.py must use explicit aws CLI subprocess, not boto3")
    post = text("scripts/verify_post_deploy.py")
    for token in ("urlopen", "smoke_passed", "checks_count", "HTTP 200", "timeout"):
        if token not in post:
            errors.append(f"verify_post_deploy.py missing smoke guardrail: {token}")
    if any(method in post for method in ("POST", "PUT", "PATCH", "DELETE")):
        errors.append("verify_post_deploy.py must only perform GET smoke probes")
    recorder = text("scripts/run_and_record.py")
    for token in ("pipeline_executed", "subprocess.run", "evidence_digest", "exit_code", "status", "FAIL", "PASS"):
        if token not in recorder:
            errors.append(f"run_and_record.py missing evidence recording token: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_56 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 56 |")
            and "56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_56:
        errors.append("service map row 56 registry entry is missing")
    else:
        if "PLANNED" in row_56 or "NOT CREATED" in row_56:
            errors.append("service map row 56 still marks reference 56 as planned/not created")
        if "NOT EXECUTED" not in row_56 and "cloud" not in row_56.lower():
            errors.append("service map row 56 must preserve honest cloud deployment status")
    for row_number, filename in (
        ("55", "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md"),
        ("54", "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("53", "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("52", "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"),
        ("51", "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"),
        ("51A", "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"),
    ):
        if f"| {row_number} |" not in map_text or filename not in map_text:
            errors.append(f"service map row {row_number} was modified or removed")
    if "reference **`57`**" not in map_text and "reference `57`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 57")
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
    errors.extend(validate_policy_and_fixtures())
    errors.extend(validate_workflow_and_helper_static_guardrails())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 56 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, policy 19-category/coverage/claims guardrails, "
        "synthetic fixture restriction, local readiness blocked fixture, workflow pin/OIDC/manual-environment/"
        "rollback audit, deploy/promotion/smoke guards, no cache/evidence residue, turn record at end, "
        "map row 56/rows 55/54/53/52/51/51A preserved and pointer 57."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
