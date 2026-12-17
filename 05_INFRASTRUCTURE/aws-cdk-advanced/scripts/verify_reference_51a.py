#!/usr/bin/env python3
"""Offline validator for reference 51A documentation and project sections.

Checks that every documented full-file section matches the actual file exactly,
that required explanatory sections and numbered Mermaid diagrams exist, that the
turn record is preserved at the end, that the advanced snapshot holds six stack
templates, that no cdk.out residue exists, and that the service map keeps the
advanced extension row 51A while the canonical pointer stays at reference 52.
It never calls AWS.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[1]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"

EXPECTED_FILES = [
    "05_INFRASTRUCTURE/aws-cdk-advanced/.gitignore",
    "05_INFRASTRUCTURE/aws-cdk-advanced/package.json",
    "05_INFRASTRUCTURE/aws-cdk-advanced/package-lock.json",
    "05_INFRASTRUCTURE/aws-cdk-advanced/tsconfig.json",
    "05_INFRASTRUCTURE/aws-cdk-advanced/cdk.json",
    "05_INFRASTRUCTURE/aws-cdk-advanced/README.md",
    "05_INFRASTRUCTURE/aws-cdk-advanced/app/main.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/advanced-config.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/network-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/ecr-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/data-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/compute-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/edge-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/stacks/observability-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk-advanced/test/advanced-lab.test.js",
    "05_INFRASTRUCTURE/aws-cdk-advanced/test/__snapshots__/advanced-lab.template.snapshot.json",
    "05_INFRASTRUCTURE/aws-cdk-advanced/scripts/validate_template.py",
    "05_INFRASTRUCTURE/aws-cdk-advanced/scripts/scan_project.py",
    "05_INFRASTRUCTURE/aws-cdk-advanced/scripts/run-local-validation.sh",
    "05_INFRASTRUCTURE/aws-cdk-advanced/scripts/verify_reference_51a.py",
]
REQUIRED_HEADINGS = [
    "# 51A — AWS CDK Advanced Isolated Capstone Lab Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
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


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 51A VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
    for index, error in enumerate(errors, start=1):
        print(f"  {index:02d}. {error}", file=sys.stderr)
    return 1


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
    diagram_headings = re.findall(r"^### Diagram 51A\.(\d+) — ", doc, re.M)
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

    required_disclosures = [
        "NOT EXECUTED",
        "ADR-0010",
        "ADR-0011",
        "audit-service",
        "invoice-service",
        "PostgreSQL",
        "Kafka",
        "catalog-service",
        "ecr:GetAuthorizationToken",
        "X-Ray",
        "residual",
        "optional",
        "reference 52",
        "52",
        "429",
        "Terraform",
        "SQS",
        "SNS",
        "DynamoDB",
        "PrivateLink",
        "VPC Link",
    ]
    for phrase in required_disclosures:
        if phrase not in doc:
            errors.append(f"missing required honest disclosure/topic: {phrase}")

    placeholder_marker = "PLACE" + "HOLDER"
    if placeholder_marker in doc:
        errors.append(f"document still contains a {placeholder_marker} marker")

    snapshot_path = PROJECT_ROOT / "test/__snapshots__/advanced-lab.template.snapshot.json"
    try:
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f"advanced snapshot cannot be loaded: {error}")
        snapshot = {}
    if len(snapshot) != 6:
        errors.append(f"snapshot must contain 6 stack templates, found {len(snapshot)}")
    total_resources = sum(len(template.get("Resources", {})) for template in snapshot.values())
    if total_resources != 169:
        errors.append(f"snapshot must contain 169 resources, found {total_resources}")

    if (PROJECT_ROOT / "cdk.out").exists():
        errors.append("cdk.out residue exists in project; synth must use a temp output directory")
    if (PROJECT_ROOT / "cdk.context.json").exists():
        errors.append("cdk.context.json residue exists in project")

    if not MAP_PATH.is_file():
        errors.append(f"service reference map missing: {MAP_PATH}")
    else:
        map_text = MAP_PATH.read_text(encoding="utf-8")
        row_51a = next(
            (
                line
                for line in map_text.splitlines()
                if line.startswith("| 51A |")
                and "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md" in line
            ),
            "",
        )
        if not row_51a:
            errors.append("service map row 51A registry entry is missing")
        if row_51a and ("PLANNED" in row_51a or "NOT CREATED" in row_51a):
            errors.append("service map registry row 51A still marks reference 51A as planned")
        if "reference **`52`**" not in map_text and "reference `52`" not in map_text:
            errors.append("service map does not point the next numbered move at reference 52")
        if "| 51 |" not in map_text:
            errors.append("service map row 51 was modified or removed")

    if errors:
        return fail(errors)
    print(
        "REFERENCE 51A VALIDATION PASSED: "
        f"{len(sections)}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{len(mermaid_blocks)} numbered Mermaid diagrams, six-stack 169-resource snapshot, "
        "required ADR-0010/ADR-0011 honesty disclosures, turn record at end, map row 51A and pointer at 52."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
