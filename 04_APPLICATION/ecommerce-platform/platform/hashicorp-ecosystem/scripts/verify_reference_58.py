#!/usr/bin/env python3
"""Offline validator for reference 58 HashiCorp non-Vault ecosystem lab.

Checks exact doc sections, required headings/disclosures, 10 Mermaid diagrams,
config/Terraform guardrails, module wiring/isolation, clean cache/state residue
and service-map row/pointer invariants. Never runs Terraform apply, Packer,
Consul, Boundary, Nomad, Vault, Docker or any cloud API.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

LAB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = LAB_ROOT.parents[3]
TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PLATFORM_REL = "04_APPLICATION/ecommerce-platform/platform/hashicorp-ecosystem"
TF_REL = "05_INFRASTRUCTURE/terraform"

EXPECTED_FILES = [
    f"{PLATFORM_REL}/.gitignore",
    f"{PLATFORM_REL}/README.md",
    f"{PLATFORM_REL}/consul/consul.hcl",
    f"{PLATFORM_REL}/consul/agent-service.hcl",
    f"{PLATFORM_REL}/consul/kv-non-secret.json",
    f"{PLATFORM_REL}/consul/config-entries/intentions.hcl",
    f"{PLATFORM_REL}/packer/hashicorp-ecosystem.pkr.hcl",
    f"{PLATFORM_REL}/packer/install-components.sh",
    f"{PLATFORM_REL}/boundary/controller.hcl",
    f"{PLATFORM_REL}/boundary/worker.hcl",
    f"{PLATFORM_REL}/nomad/server.hcl",
    f"{PLATFORM_REL}/nomad/client.hcl",
    f"{PLATFORM_REL}/nomad/probe.nomad.hcl",
    f"{PLATFORM_REL}/scripts/validate_ecosystem.py",
    f"{PLATFORM_REL}/scripts/scan_project.py",
    f"{PLATFORM_REL}/scripts/run-local-validation.sh",
    f"{PLATFORM_REL}/tests/test_hashicorp_ecosystem.py",
    f"{PLATFORM_REL}/scripts/verify_reference_58.py",
    f"{TF_REL}/modules/consul/versions.tf",
    f"{TF_REL}/modules/consul/variables.tf",
    f"{TF_REL}/modules/consul/main.tf",
    f"{TF_REL}/modules/consul/user_data.sh.tftpl",
    f"{TF_REL}/modules/consul/outputs.tf",
    f"{TF_REL}/modules/consul/README.md",
    f"{TF_REL}/modules/hashicorp-packer/versions.tf",
    f"{TF_REL}/modules/hashicorp-packer/variables.tf",
    f"{TF_REL}/modules/hashicorp-packer/main.tf",
    f"{TF_REL}/modules/hashicorp-packer/outputs.tf",
    f"{TF_REL}/modules/hashicorp-packer/README.md",
    f"{TF_REL}/modules/boundary/versions.tf",
    f"{TF_REL}/modules/boundary/variables.tf",
    f"{TF_REL}/modules/boundary/main.tf",
    f"{TF_REL}/modules/boundary/user_data.sh.tftpl",
    f"{TF_REL}/modules/boundary/outputs.tf",
    f"{TF_REL}/modules/boundary/README.md",
    f"{TF_REL}/modules/nomad-lab/versions.tf",
    f"{TF_REL}/modules/nomad-lab/variables.tf",
    f"{TF_REL}/modules/nomad-lab/main.tf",
    f"{TF_REL}/modules/nomad-lab/user_data.sh.tftpl",
    f"{TF_REL}/modules/nomad-lab/outputs.tf",
    f"{TF_REL}/modules/nomad-lab/README.md",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/versions.tf",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/variables.tf",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/main.tf",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/outputs.tf",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/tests/hashicorp_ecosystem.tftest.hcl",
    f"{TF_REL}/labs/58-hashicorp-ecosystem/.terraform.lock.hcl",
]

REQUIRED_HEADINGS = [
    "# 58 — HashiCorp Packer, Consul, Boundary and Nomad Ecosystem Lab: Immutable EC2 AMI, Discovery, Advanced Operator Access, Comparison Runtime and Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud/lab-only procedure (documented only, NOT EXECUTED)",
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
    "ECS Fargate",
    "primary runtime",
    "Consul",
    "Packer",
    "Boundary",
    "Nomad",
    "Vault",
    "reference 43",
    "reference 57",
    "reference 59",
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
    "1.8.4",
    "6.75.0",
    "8 tests",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 58 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 58\.(\d+) — ", doc, re.M)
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
    errors.extend(table_width_errors(doc, "doc 58"))
    return errors, len(sections), len(mermaid_blocks)


def validate_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    expected_platform = {path[len(PLATFORM_REL) + 1:] for path in EXPECTED_FILES if path.startswith(PLATFORM_REL + "/")}
    expected_tf = {path[len(TF_REL) + 1:] for path in EXPECTED_FILES if path.startswith(TF_REL + "/")}
    actual_platform: set[str] = set()
    actual_tf: set[str] = set()
    scan_bases = [
        (LAB_ROOT, PLATFORM_REL, actual_platform),
        (TF_ROOT / "modules/consul", f"{TF_REL}/modules/consul", actual_tf),
        (TF_ROOT / "modules/hashicorp-packer", f"{TF_REL}/modules/hashicorp-packer", actual_tf),
        (TF_ROOT / "modules/boundary", f"{TF_REL}/modules/boundary", actual_tf),
        (TF_ROOT / "modules/nomad-lab", f"{TF_REL}/modules/nomad-lab", actual_tf),
        (TF_ROOT / "labs/58-hashicorp-ecosystem", f"{TF_REL}/labs/58-hashicorp-ecosystem", actual_tf),
    ]
    for base, prefix, collector in scan_bases:
        if not base.is_dir():
            errors.append(f"expected directory missing: {prefix}")
            continue
        for path in base.rglob("*"):
            relative_parts = path.relative_to(base).parts
            if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"} for part in relative_parts):
                errors.append(f"cache residue in reference 58 path: {path.relative_to(WORKSPACE_ROOT)}")
                continue
            if not path.is_file():
                continue
            relative = path.relative_to(WORKSPACE_ROOT).as_posix()
            if prefix == PLATFORM_REL:
                actual_platform.add(path.relative_to(base).as_posix())
            else:
                actual_tf.add(relative[len(TF_REL) + 1:])
            if path.suffix in {".pyc", ".pyo", ".sqlite", ".sqlite3", ".log"}:
                errors.append(f"cache/db/log residue in reference 58 path: {relative}")
            if path.name in {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan", "packer-manifest.json", "crash.log"}:
                errors.append(f"state/plan/secret residue in reference 58 path: {relative}")
            if path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
                errors.append(f"state/plan residue in reference 58 path: {relative}")
    for label, actual, expected in (
        ("platform lab", actual_platform, expected_platform),
        ("Terraform modules/lab", actual_tf, expected_tf),
    ):
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        if missing:
            errors.append(f"missing {label} files: {missing}")
        if extra:
            errors.append(f"unexpected files in {label}: {extra}")
    return errors


def validate_guardrails() -> list[str]:
    errors: list[str] = []
    sys.path.insert(0, str(LAB_ROOT / "scripts"))
    try:
        from validate_ecosystem import validate_ecosystem
    except Exception as error:
        return [f"validate_ecosystem cannot be imported: {error}"]
    try:
        report = validate_ecosystem()
    except Exception as error:
        return [f"validate_ecosystem execution failed: {error}"]
    if not report.get("passed"):
        errors.extend(f"ecosystem validator: {item}" for item in report.get("errors", [])[:20])
    if report.get("cloud_actions") != "NOT EXECUTED" or report.get("product_binaries_executed") != "NOT EXECUTED":
        errors.append("ecosystem report must keep product binaries and cloud actions NOT EXECUTED")
    if report.get("checks_passed", 0) < 400:
        errors.append(f"expected at least 400 ecosystem checks, got {report.get('checks_passed')}")

    module_texts: dict[str, str] = {}
    for module in ("consul", "hashicorp-packer", "boundary", "nomad-lab"):
        module_dir = TF_ROOT / "modules" / module
        module_texts[module] = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(module_dir.glob("*"))
            if path.is_file()
        )
    for module in ("consul", "boundary", "nomad-lab"):
        main = (TF_ROOT / "modules" / module / "main.tf").read_text(encoding="utf-8")
        for forbidden in (
            "associate_public_ip_address = true",
            "map_public_ip_on_launch = true",
            'http_tokens                 = "optional"',
            "encrypted             = false",
            "ingress {",
            "egress {",
        ):
            if forbidden in main:
                errors.append(f"module {module} main.tf contains forbidden pattern: {forbidden}")
        for forbidden in ("0.0.0.0/0",):
            if f"cidr_ipv4         = {forbidden}" in main:
                errors.append(f"module {module} main.tf allows public CIDR")
    packer_main = (TF_ROOT / "modules/hashicorp-packer/main.tf").read_text(encoding="utf-8")
    for forbidden in ('Action = "*"', 'Action   = "*"', "iam:*", "0.0.0.0/0"):
        if forbidden in packer_main:
            errors.append(f"hashicorp-packer module contains forbidden wildcard/public pattern: {forbidden}")
    packer_vars = (TF_ROOT / "modules/hashicorp-packer/variables.tf").read_text(encoding="utf-8")
    if 'contains(["ec2"], var.target_workload)' not in packer_vars:
        errors.append("hashicorp-packer must reject non-EC2/Fargate workload targets")
    for module in ("consul", "hashicorp-packer", "boundary", "nomad-lab"):
        variables = (TF_ROOT / "modules" / module / "variables.tf").read_text(encoding="utf-8")
        for tag in ("env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"):
            if tag not in variables:
                errors.append(f"module {module} variables.tf missing required tag validation: {tag}")
        readme = (TF_ROOT / "modules" / module / "README.md").read_text(encoding="utf-8")
        for token in ("NOT EXECUTED", "zero cost", "teardown", "residual", "expiry"):
            if token not in readme:
                errors.append(f"module {module} README missing honest limitation: {token}")

    lab_main = (TF_ROOT / "labs/58-hashicorp-ecosystem/main.tf").read_text(encoding="utf-8")
    for module in ("consul", "hashicorp-packer", "boundary", "nomad-lab"):
        if f"../../modules/{module}" not in lab_main:
            errors.append(f"lab root does not wire module: {module}")
    if lab_main.count("tags") < 4:
        errors.append("lab root must pass common tags to all four modules")
    aws_dev_main = (TF_ROOT / "environments/aws-dev/main.tf").read_text(encoding="utf-8")
    for marker in ("modules/consul", "modules/boundary", "modules/nomad-lab", "modules/hashicorp-packer", "58-hashicorp-ecosystem"):
        if marker in aws_dev_main:
            errors.append(f"aws-dev root must not reference reference 58 lab artifact: {marker}")

    platform_readme = (LAB_ROOT / "README.md").read_text(encoding="utf-8")
    for token in (
        "ECS Fargate remains the primary runtime",
        "NOT EXECUTED",
        "teardown",
        "residual",
        "zero cost is never claimed",
        "time-boxed",
        "reference `43`",
        "HC-01",
        "HC-08",
    ):
        if token not in platform_readme:
            errors.append(f"platform README missing required boundary/runbook token: {token}")
    packer_template = (LAB_ROOT / "packer/hashicorp-ecosystem.pkr.hcl").read_text(encoding="utf-8")
    for token in ('version = "= 1.8.4"', "base_image_checksum", "consul_sha256", "boundary_sha256", "nomad_sha256", "install-components.sh"):
        if token not in packer_template:
            errors.append(f"Packer template missing pinned checksum/plugin token: {token}")
    for forbidden in ("ssh_password", "aws_secret_access_key", ":latest"):
        if forbidden in packer_template:
            errors.append(f"Packer template contains forbidden token: {forbidden}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_58 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 58 |")
            and "58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_58:
        errors.append("service map row 58 registry entry is missing")
    else:
        if "PLANNED" in row_58 or "NOT CREATED" in row_58:
            errors.append("service map row 58 still marks reference 58 as planned/not created")
        if "NOT EXECUTED" not in row_58:
            errors.append("service map row 58 must preserve honest cloud/lab status NOT EXECUTED")
    for row_number, filename in (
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
    if "reference **`59`**" not in map_text and "reference `59`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 59")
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
        "REFERENCE 58 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, Consul/Packer/Boundary/Nomad local configs + 4 Terraform modules "
        "and isolated lab root guardrails, ECS Fargate primary/comparison-only decision boundary, "
        "no cache/state residue, turn record at end, map row 58/rows 57–51A preserved and pointer 59."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
