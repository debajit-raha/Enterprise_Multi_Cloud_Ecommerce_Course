#!/usr/bin/env python3
"""Offline validator for reference 51 documentation and project sections.

Checks that every documented full-file section matches the actual file exactly,
that required explanatory sections and numbered Mermaid diagrams exist, that the
turn record is preserved at the end, and that the service map points to 52.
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
    "04_APPLICATION/ecommerce-platform/docs/51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"

EXPECTED_FILES = [
    "05_INFRASTRUCTURE/aws-cdk/.gitignore",
    "05_INFRASTRUCTURE/aws-cdk/package.json",
    "05_INFRASTRUCTURE/aws-cdk/package-lock.json",
    "05_INFRASTRUCTURE/aws-cdk/tsconfig.json",
    "05_INFRASTRUCTURE/aws-cdk/cdk.json",
    "05_INFRASTRUCTURE/aws-cdk/README.md",
    "05_INFRASTRUCTURE/aws-cdk/app/main.ts",
    "05_INFRASTRUCTURE/aws-cdk/stacks/lab-config.ts",
    "05_INFRASTRUCTURE/aws-cdk/stacks/ecom-cdk-lab-stack.ts",
    "05_INFRASTRUCTURE/aws-cdk/test/ecom-cdk-lab.test.js",
    "05_INFRASTRUCTURE/aws-cdk/test/__snapshots__/ecom-cdk-lab.template.snapshot.json",
    "05_INFRASTRUCTURE/aws-cdk/scripts/validate_template.py",
    "05_INFRASTRUCTURE/aws-cdk/scripts/scan_project.py",
    "05_INFRASTRUCTURE/aws-cdk/scripts/run-local-validation.sh",
    "05_INFRASTRUCTURE/aws-cdk/scripts/verify_reference_51.py",
]
REQUIRED_HEADINGS = [
    "# 51 — AWS CDK Isolated Lab Full Reference",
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
    print(f"REFERENCE 51 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 51\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, {len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != 8:
        errors.append(f"expected 8 Mermaid diagrams, found {len(mermaid_blocks)}")
    numbered = [int(number) for number in diagram_headings]
    if numbered != list(range(1, len(mermaid_blocks) + 1)):
        errors.append(f"Mermaid diagram headings must be numbered sequentially from 1: {numbered}")
    for index, block in enumerate(mermaid_blocks, start=1):
        if "classDef" not in block:
            errors.append(f"Mermaid diagram {index} is missing high-contrast classDef styling")
        if "%%{init:" not in block:
            errors.append(f"Mermaid diagram {index} is missing the high-contrast init theme")
        if not re.search(r"\bL\d+|\bD\d+|\bS\d+|\bT\d+|\bC\d+|\bR\d+|\bQ\d+", block):
            errors.append(f"Mermaid diagram {index} has no numbered nodes")

    required_disclosures = [
        "NOT EXECUTED",
        "ADR-0010",
        "ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED",
        "ecr:GetAuthorizationToken",
        "catalog.events.publisher.enabled",
        "Terraform",
        "DynamoDB",
        "residual",
    ]
    for phrase in required_disclosures:
        if phrase not in doc:
            errors.append(f"missing required honest disclosure/topic: {phrase}")

    placeholder_marker = "PLACE" + "HOLDER"
    if placeholder_marker in doc:
        errors.append(f"document still contains a {placeholder_marker} marker")

    if json.loads((PROJECT_ROOT / "test/__snapshots__/ecom-cdk-lab.template.snapshot.json").read_text())["Resources"]:
        snapshot = json.loads(
            (PROJECT_ROOT / "test/__snapshots__/ecom-cdk-lab.template.snapshot.json").read_text()
        )
        if len(snapshot["Resources"]) != 42:
            errors.append("snapshot must contain 42 resources")
    if (PROJECT_ROOT / "cdk.out").exists():
        errors.append("cdk.out residue exists in project; synth must use a temp output directory")

    if not MAP_PATH.is_file():
        errors.append(f"service reference map missing: {MAP_PATH}")
    else:
        map_text = MAP_PATH.read_text(encoding="utf-8")
        row_51 = next(
            (
                line
                for line in map_text.splitlines()
                if line.startswith("| 51 |")
                and "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md" in line
            ),
            "",
        )
        if not row_51:
            errors.append("service map row 52/registry entry for reference 51 missing")
        if row_51 and ("PLANNED" in row_51 or "NOT CREATED" in row_51):
            errors.append("service map registry row 51 still marks reference 51 as planned")
        if "reference **`52`**" not in map_text and "reference `52`" not in map_text:
            errors.append("service map does not point the next numbered move at reference 52")

    if errors:
        return fail(errors)
    print(
        "REFERENCE 51 VALIDATION PASSED: "
        f"{len(sections)}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{len(mermaid_blocks)} numbered Mermaid diagrams, "
        "required ADR-0010 honesty disclosures, turn record at end, map pointer at 52."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
