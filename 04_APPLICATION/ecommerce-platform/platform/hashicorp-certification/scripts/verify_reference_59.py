#!/usr/bin/env python3
"""Offline validator for reference 59 HashiCorp certification hands-on path.

Checks exact doc sections, required headings/disclosures, 10 Mermaid diagrams,
local certification configs/drills/catalog, Terraform integration guardrails,
clean cache/state residue and service-map row/pointer invariants. Never runs
Docker, Packer, Vault, Consul, Boundary, Nomad, Terraform apply or cloud APIs.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

LAB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = LAB_ROOT.parents[3]
TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "59-HASHICORP_CERTIFICATION_HANDSON_PATH_VAULT_CONSUL_PACKER_BOUNDARY_NOMAD_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PLATFORM_REL = "04_APPLICATION/ecommerce-platform/platform/hashicorp-certification"

EXPECTED_FILES = [
    f"{PLATFORM_REL}/.gitignore",
    f"{PLATFORM_REL}/README.md",
    f"{PLATFORM_REL}/catalog/certification-map.json",
    f"{PLATFORM_REL}/vault/policies/order-service-readonly.hcl",
    f"{PLATFORM_REL}/vault/policies/payment-service-isolated.hcl",
    f"{PLATFORM_REL}/vault/database-config-drill.json",
    f"{PLATFORM_REL}/vault/database-roles.json",
    f"{PLATFORM_REL}/vault/order-role.sql",
    f"{PLATFORM_REL}/vault/order-revoke.sql",
    f"{PLATFORM_REL}/vault/audit-device.json",
    f"{PLATFORM_REL}/consul/consul.hcl",
    f"{PLATFORM_REL}/consul/agent-service.hcl",
    f"{PLATFORM_REL}/consul/kv-non-secret.json",
    f"{PLATFORM_REL}/consul/intentions.hcl",
    f"{PLATFORM_REL}/packer/cert-ami.pkr.hcl",
    f"{PLATFORM_REL}/packer/install-cert-components.sh",
    f"{PLATFORM_REL}/boundary/controller.hcl",
    f"{PLATFORM_REL}/boundary/worker.hcl",
    f"{PLATFORM_REL}/boundary/targets.json",
    f"{PLATFORM_REL}/nomad/server.hcl",
    f"{PLATFORM_REL}/nomad/client.hcl",
    f"{PLATFORM_REL}/nomad/cert-probe.nomad.hcl",
    f"{PLATFORM_REL}/drills/vault.json",
    f"{PLATFORM_REL}/drills/consul.json",
    f"{PLATFORM_REL}/drills/packer.json",
    f"{PLATFORM_REL}/drills/boundary.json",
    f"{PLATFORM_REL}/drills/nomad.json",
    f"{PLATFORM_REL}/scripts/validate_certification_lab.py",
    f"{PLATFORM_REL}/scripts/scan_project.py",
    f"{PLATFORM_REL}/scripts/plan_drills.py",
    f"{PLATFORM_REL}/scripts/run-local-validation.sh",
    f"{PLATFORM_REL}/tests/test_hashicorp_certification.py",
    f"{PLATFORM_REL}/scripts/verify_reference_59.py",
]

REQUIRED_HEADINGS = [
    "# 59 — HashiCorp Certification Hands-On Path: Vault, Consul, Packer, Boundary and Nomad Full Reference",
    "## Clear classification",
    "## Start here",
    "## Certification domain map and official-source verification",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Certification lab procedure (documented only, NOT EXECUTED)",
    "## Turn record / chat transcript",
]
REQUIRED_DISCLOSURES = [
    "NOT EXECUTED",
    "local/offline",
    "Python 3.12.12",
    "Terraform 1.17.2",
    "ECS Fargate",
    "primary runtime",
    "official",
    "exam version",
    "domain weights",
    "question dump",
    "Vault",
    "reference 43",
    "reference 58",
    "reference 59",
    "Consul",
    "Packer",
    "Boundary",
    "Nomad",
    "non-secret",
    "ACL",
    "intentions",
    "Connect",
    "mTLS",
    "immutable",
    "checksum",
    "sha256",
    "scan",
    "EC2",
    "Fargate",
    "credential brokering",
    "OIDC",
    "JWT",
    "comparison-only",
    "new ADR",
    "time-boxed",
    "expiry",
    "budget",
    "teardown",
    "residual",
    "billing lag",
    "zero cost",
    "HC-01",
    "HC-08",
    "feature parity",
    "cross-cloud equivalence",
    "PQC",
    "managed HCP",
    "KV v2",
    "seal/unseal",
    "audit",
    "lease",
    "dynamic",
    "modules/hashicorp-vault",
    "modules/consul",
    "modules/hashicorp-packer",
    "modules/boundary",
    "modules/nomad-lab",
    "33 exact",
    "10 numbered Mermaid",
]
FILE_SECTION_PATTERN = re.compile(
    r"^### File \d+ — `(?P<path>[^`]+)`[^\n]*\n\n"
    r".*?\n\n"
    r"````[A-Za-z0-9_-]*\n"
    r"(?P<content>.*?)\n"
    r"````\n",
    re.M | re.S,
)
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 59 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 59\.(\d+) — ", doc, re.M)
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
    errors.extend(table_width_errors(doc, "doc 59"))
    return errors, len(sections), len(mermaid_blocks)


def validate_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    expected_platform = {path[len(PLATFORM_REL) + 1:] for path in EXPECTED_FILES}
    actual_platform: set[str] = set()
    if not LAB_ROOT.is_dir():
        return [f"expected directory missing: {PLATFORM_REL}"]
    for path in LAB_ROOT.rglob("*"):
        relative_parts = path.relative_to(LAB_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"} for part in relative_parts):
            errors.append(f"cache residue in reference 59 path: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        actual_platform.add(path.relative_to(LAB_ROOT).as_posix())
        relative = path.relative_to(WORKSPACE_ROOT).as_posix()
        if path.suffix in {".pyc", ".pyo", ".sqlite", ".sqlite3", ".log"}:
            errors.append(f"cache/db/log residue in reference 59 path: {relative}")
        if path.name in {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan", "packer-manifest.json", "crash.log"}:
            errors.append(f"state/plan/secret residue in reference 59 path: {relative}")
        if path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
            errors.append(f"state/plan residue in reference 59 path: {relative}")
    missing = sorted(expected_platform - actual_platform)
    extra = sorted(actual_platform - expected_platform)
    if missing:
        errors.append(f"missing certification lab files: {missing}")
    if extra:
        errors.append(f"unexpected files in certification lab: {extra}")

    vault_module = TF_ROOT / "modules" / "hashicorp-vault"
    if vault_module.exists():
        errors.append("modules/hashicorp-vault must remain NOT CREATED in reference 59")
    aws_dev_main = TF_ROOT / "environments" / "aws-dev" / "main.tf"
    aws_dev_text = aws_dev_main.read_text(encoding="utf-8") if aws_dev_main.is_file() else ""
    for marker in ("modules/consul", "modules/boundary", "modules/nomad-lab", "modules/hashicorp-packer", "modules/hashicorp-vault", "hashicorp-ecosystem", "hashicorp-certification"):
        if marker in aws_dev_text:
            errors.append(f"aws-dev root must not reference certification lab integration marker: {marker}")
    certification_tf = sorted(path.relative_to(WORKSPACE_ROOT).as_posix() for path in LAB_ROOT.rglob("*.tf")) if LAB_ROOT.is_dir() else []
    if certification_tf:
        errors.append(f"certification lab must remain static with no Terraform files: {certification_tf}")
    return errors


def validate_guardrails() -> list[str]:
    errors: list[str] = []
    scripts = str(LAB_ROOT / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    try:
        from validate_certification_lab import validate_certification_lab, run_policy_mutation_checks, run_terraform_integration_mutation_checks
        from plan_drills import build_plan
    except Exception as error:
        return [f"certification validator/planner cannot be imported: {error}"]
    try:
        report = validate_certification_lab()
    except Exception as error:
        return [f"certification validator execution failed: {error}"]
    if not report.get("passed"):
        errors.extend(f"certification validator: {item}" for item in report.get("errors", [])[:20])
    for key in ("product_binaries_executed", "docker_drills_executed", "packer_build_executed", "cloud_actions"):
        if report.get(key) != "NOT EXECUTED":
            errors.append(f"certification report must keep {key} at NOT EXECUTED")
    if report.get("checks_passed", 0) < 350:
        errors.append(f"expected at least 350 certification checks, got {report.get('checks_passed')}")
    try:
        mutations = run_policy_mutation_checks()
    except Exception as error:
        return errors + [f"policy mutation self-test execution failed: {error}"]
    if not mutations.get("passed") or mutations.get("mutations_tested", 0) < 20:
        errors.append(f"policy mutation self-test failed: {mutations.get('failed_mutations')}")
    try:
        tf_mutations = run_terraform_integration_mutation_checks()
    except Exception as error:
        errors.append(f"Terraform integration mutation self-test failed to run: {error}")
    else:
        if not tf_mutations.get("passed") or tf_mutations.get("mutations_tested", 0) < 6:
            errors.append(f"Terraform integration unsafe mutations were not all rejected: {tf_mutations.get('failed_mutations')}")
    try:
        plan = build_plan()
    except Exception as error:
        errors.append(f"planner failed to build plan: {error}")
    else:
        if plan.get("status") != "NOT EXECUTED" or plan.get("execution_performed") is not False or len(plan.get("products", [])) != 5:
            errors.append("planner must produce 5 product plans with explicit NOT EXECUTED and execution_performed=false")
    catalog_path = LAB_ROOT / "catalog/certification-map.json"
    if catalog_path.is_file():
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        if catalog.get("official_source_verification", {}).get("exam_versions_claimed") is not False:
            errors.append("catalog must not claim exam versions")
        if catalog.get("runtime_decision", {}).get("primary_runtime") != "ecs-fargate":
            errors.append("catalog must keep ECS Fargate as primary runtime")
    readme = (LAB_ROOT / "README.md").read_text(encoding="utf-8") if (LAB_ROOT / "README.md").is_file() else ""
    for token in (
        "ECS Fargate remains the primary runtime",
        "Official exam versions must be verified",
        "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
        "NOT EXECUTED",
        "teardown",
        "residual",
        "billing lag",
        "zero cost is never claimed",
        "HC-01",
        "modules/hashicorp-vault",
        "modules/consul",
        "modules/hashicorp-packer",
        "modules/boundary",
        "modules/nomad-lab",
    ):
        if token not in readme:
            errors.append(f"certification README missing required boundary/runbook token: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_59 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 59 |")
            and "59-HASHICORP_CERTIFICATION_HANDSON_PATH_VAULT_CONSUL_PACKER_BOUNDARY_NOMAD_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_59:
        errors.append("service map row 59 registry entry is missing")
    else:
        if "PLANNED" in row_59 or "NOT CREATED" in row_59:
            errors.append("service map row 59 still marks reference 59 as planned/not created")
        if "NOT EXECUTED" not in row_59:
            errors.append("service map row 59 must preserve honest Docker/product/cloud status NOT EXECUTED")
    for row_number, filename in (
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
    if "reference **`60`**" not in map_text and "reference `60`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 60")
    if "reference `59`" not in map_text:
        errors.append("service map must preserve reference 59 validation/pointer context for reference 58 verifier compatibility")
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
    errors.extend(validate_files_and_hygiene())
    errors.extend(validate_guardrails())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 59 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, Vault/Consul/Packer/Boundary/Nomad local configs and five "
        "NOT EXECUTED drill plans, planner, unsafe-mutation and Terraform integration guardrails, "
        "no cache/state residue, turn record at end, map row 59/rows 58-51A preserved and pointer 60."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
