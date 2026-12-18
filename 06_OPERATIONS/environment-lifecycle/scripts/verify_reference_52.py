#!/usr/bin/env python3
"""Offline validator for reference 52 documentation and project sections.

Checks that every documented full-file section matches the actual file exactly,
that required explanatory sections and 10 numbered high-contrast Mermaid
diagrams exist, that the turn record is final, that policy invariants hold,
that no local runtime state/plan residue exists in the project, and that the
service map has row 52, preserves rows 51/51A, points to reference 53 and has
zero pipe-table width mismatches. It never calls AWS or Terraform.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[1]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
POLICY_PATH = PROJECT_ROOT / "lifecycle_policy.json"

EXPECTED_FILES = [
    "06_OPERATIONS/environment-lifecycle/.gitignore",
    "06_OPERATIONS/environment-lifecycle/README.md",
    "06_OPERATIONS/environment-lifecycle/lifecycle_policy.json",
    "06_OPERATIONS/environment-lifecycle/lifecycle.py",
    "06_OPERATIONS/environment-lifecycle/probe_server.py",
    "06_OPERATIONS/environment-lifecycle/bin/env",
    "06_OPERATIONS/environment-lifecycle/bin/env.cmd",
    "06_OPERATIONS/environment-lifecycle/bin/env.ps1",
    "06_OPERATIONS/environment-lifecycle/tests/test_lifecycle.py",
    "06_OPERATIONS/environment-lifecycle/scripts/scan_project.py",
    "06_OPERATIONS/environment-lifecycle/scripts/verify_reference_52.py",
    "06_OPERATIONS/environment-lifecycle/scripts/run-local-validation.sh",
    "06_OPERATIONS/README.md",
]
REQUIRED_HEADINGS = [
    "# 52 — Environment Lifecycle: Check, Plan, Up, Status, Logs, Test, Down and Residual-Check Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud-only procedure (documented only, NOT EXECUTED)",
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
    "local-demo",
    "aws-dev",
    "ephemeral-demo",
    "retain-demo-data",
    "production",
    "ALLOW_CLOUD_LIFECYCLE",
    "ALLOW_CLOUD_READ",
    "LIFECYCLE_EXPECTED_ACCOUNT_ID",
    "LIFECYCLE_EXPIRY",
    "AWS_PROFILE",
    "backend.hcl",
    "env/aws-dev/terraform.tfstate",
    "state backend",
    "typed",
    "residual",
    "billing lag",
    "24",
    "zero cost",
    "Terraform",
    "KMS",
    "kms list-keys",
    "Confluent Cloud",
    "Windows",
    "pwsh",
    "no AWS credentials",
    "reference 51A",
    "53",
]


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 52 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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


def main() -> int:
    errors: list[str] = []
    if not DOC_PATH.is_file():
        print(f"reference doc missing: {DOC_PATH}", file=sys.stderr)
        return 2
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
    diagram_headings = re.findall(r"^### Diagram 52\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, {len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != 10:
        errors.append(f"expected 10 Mermaid diagrams, found {len(mermaid_blocks)}")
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

    try:
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f"policy cannot be loaded: {error}")
        policy = {}
    if policy:
        if policy.get("schema_version") != 1:
            errors.append("policy schema_version must be 1")
        if set(policy.get("allowed_environments", {})) != {"local-demo", "aws-dev"}:
            errors.append("policy allowed environments must be exactly local-demo and aws-dev")
        if policy.get("cloud", {}).get("allowed_profiles") != ["ephemeral-demo"]:
            errors.append("cloud allowed profiles must be exactly ephemeral-demo")
        if policy.get("persistence_profiles", {}).get("production", {}).get("allowed") is not False:
            errors.append("production persistence profile must be disallowed")
        if not policy.get("persistence_profiles", {}).get("retain-demo-data", {}).get("local_only"):
            errors.append("retain-demo-data must be local_only")
        if policy.get("cloud", {}).get("billing_lag_hours") != 24:
            errors.append("policy billing_lag_hours must be 24")
        if len(policy.get("residual_categories", [])) != 18:
            errors.append("policy must contain 18 residual categories")
        if len(policy.get("local_residual", [])) != 5:
            errors.append("policy must contain 5 local residual rows")
        refused = {"prod", "production", "shared", "platform", "default", "unknown"}
        if not refused <= set(policy.get("refused_environment_names", [])):
            errors.append("policy refused_environment_names missing required entries")

    if (PROJECT_ROOT / ".lifecycle").exists():
        errors.append("runtime .lifecycle residue exists in project; validation must use a temp state root")
    plan_residue = [
        str(path.relative_to(WORKSPACE_ROOT))
        for path in PROJECT_ROOT.rglob("*.tfplan")
        if "__pycache__" not in path.parts
    ]
    if plan_residue:
        errors.append(f"Terraform plan residue exists in project: {plan_residue}")

    errors.extend(table_width_errors(doc, "doc 52"))

    if not MAP_PATH.is_file():
        errors.append(f"service reference map missing: {MAP_PATH}")
    else:
        map_text = MAP_PATH.read_text(encoding="utf-8")
        row_52 = next(
            (
                line
                for line in map_text.splitlines()
                if line.startswith("| 52 |")
                and "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md" in line
            ),
            "",
        )
        if not row_52:
            errors.append("service map row 52 registry entry is missing")
        if row_52 and ("PLANNED" in row_52 or "NOT CREATED" in row_52):
            errors.append("service map registry row 52 still marks reference 52 as planned/not created")
        if "| 51 |" not in map_text or "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md" not in map_text:
            errors.append("service map row 51 was modified or removed")
        if "| 51A |" not in map_text or "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md" not in map_text:
            errors.append("service map row 51A was modified or removed")
        if "reference **`53`**" not in map_text and "reference `53`" not in map_text:
            errors.append("service map does not point the next numbered move at reference 53")
        map_width_errors = table_width_errors(map_text, "SERVICE_REFERENCE_MAP.md")
        if map_width_errors:
            errors.extend(map_width_errors[:10])
        else:
            print("Service map table-width check: 0 errors.")

    if errors:
        return fail(errors)
    print(
        "REFERENCE 52 VALIDATION PASSED: "
        f"{len(sections)}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{len(mermaid_blocks)} numbered Mermaid diagrams, policy invariants, no runtime/plan residue, "
        "turn record at end, map row 52 preserved rows 51/51A and canonical pointer 53."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
