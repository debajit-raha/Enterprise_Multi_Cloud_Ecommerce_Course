#!/usr/bin/env python3
"""Offline validator for reference 57 OpenShift decision + isolated lab.

Checks exact doc sections, required headings/disclosures, 10 Mermaid diagrams,
ADR-0022 decision boundary, offline kustomize render/policy checks, probe
guardrails, clean cache/state residue and service-map row/pointer invariants.
Never runs oc/kubectl apply, starts a cluster or calls a cloud API.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

LAB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = LAB_ROOT.parents[1]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
ADR_RELATIVE = "02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md"
ADR_PATH = WORKSPACE_ROOT / ADR_RELATIVE
LAB_REL = "05_INFRASTRUCTURE/openshift-lab"

EXPECTED_FILES = [
    ADR_RELATIVE,
    f"{LAB_REL}/README.md",
    f"{LAB_REL}/kustomization.yaml",
    f"{LAB_REL}/namespace.yaml",
    f"{LAB_REL}/resource-governance.yaml",
    f"{LAB_REL}/rbac.yaml",
    f"{LAB_REL}/network-policies.yaml",
    f"{LAB_REL}/deployment.yaml",
    f"{LAB_REL}/service.yaml",
    f"{LAB_REL}/route.yaml",
    f"{LAB_REL}/hpa.yaml",
    f"{LAB_REL}/pdb.yaml",
    f"{LAB_REL}/probe_server.py",
    f"{LAB_REL}/scripts/validate_lab.py",
    f"{LAB_REL}/scripts/scan_project.py",
    f"{LAB_REL}/scripts/run-local-validation.sh",
    f"{LAB_REL}/scripts/verify_reference_57.py",
    f"{LAB_REL}/tests/test_openshift_lab.py",
]

REQUIRED_HEADINGS = [
    "# 57 — OpenShift Isolated Lab and Runtime Decision: ADR-0022, Kustomize Manifests, Offline Validator, Probe Smoke and Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud/cluster-only procedure (documented only, NOT EXECUTED)",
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
    "ADR-0022",
    "ECS Fargate",
    "primary runtime",
    "optional",
    "isolated",
    "OpenShift Local",
    "ROSA",
    "Kubernetes",
    "namespace",
    "Route",
    "HPA",
    "NetworkPolicy",
    "ResourceQuota",
    "LimitRange",
    "RBAC",
    "ServiceAccount",
    "ClusterIP",
    "kubectl kustomize",
    "restricted",
    "non-root",
    "read-only",
    "no committed Secret",
    "immutable digest",
    "python:3.12.12-slim",
    "sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c",
    "time-boxed",
    "expiry",
    "budget",
    "teardown",
    "residual",
    "zero cost",
    "billing lag",
    "cluster-admin",
    "typed",
    "reference 56",
    "reference 58",
    "feature parity",
    "cross-cloud equivalence",
    "/health/live",
    "/health/ready",
    "404",
    "405",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 57 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 57\.(\d+) — ", doc, re.M)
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
    errors.extend(table_width_errors(doc, "doc 57"))
    return errors, len(sections), len(mermaid_blocks)


def validate_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    expected_lab = {path[len(LAB_REL) + 1:] for path in EXPECTED_FILES if path.startswith(LAB_REL + "/")}
    actual_lab: set[str] = set()
    for path in LAB_ROOT.rglob("*"):
        relative_parts = path.relative_to(LAB_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache"} for part in relative_parts):
            errors.append(f"cache residue in OpenShift lab: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if relative_parts and relative_parts[0] in {"rendered", "tmp", "evidence"}:
            errors.append(f"temporary residue in OpenShift lab: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(LAB_ROOT).as_posix()
        actual_lab.add(relative)
        if path.suffix in {".pyc", ".pyo", ".sqlite", ".sqlite3", ".log"}:
            errors.append(f"cache/db/log residue in OpenShift lab: {relative}")
        if path.name in {"kubeconfig", "config", "backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan"}:
            errors.append(f"state/kubeconfig/secret residue in OpenShift lab: {relative}")
    extra = sorted(actual_lab - expected_lab)
    missing = sorted(expected_lab - actual_lab)
    if missing:
        errors.append(f"missing OpenShift lab files: {missing}")
    if extra:
        errors.append(f"unexpected files in OpenShift lab: {extra}")
    if not ADR_PATH.is_file():
        errors.append(f"ADR-0022 missing: {ADR_RELATIVE}")
    return errors


def validate_decision_and_manifests() -> list[str]:
    errors: list[str] = []
    if ADR_PATH.is_file():
        adr = " ".join(ADR_PATH.read_text(encoding="utf-8").split())
        for token in (
            "Status: **PROPOSED",
            "ECS Fargate remains the primary AWS runtime",
            "optional, isolated, comparison/teaching-lab only",
            "does not approve OpenShift as a primary or additional production runtime",
            "No resource, namespace, network, image registry/repository, service account, secret",
            "new ADR with explicit",
            "NOT EXECUTED",
            "zero cost is never claimed",
            "teardown",
            "residual",
            "billing lag",
        ):
            if token not in adr:
                errors.append(f"ADR-0022 missing decision/evidence token: {token}")
    manifest_text = ""
    for filename in (
        "kustomization.yaml",
        "namespace.yaml",
        "resource-governance.yaml",
        "rbac.yaml",
        "network-policies.yaml",
        "deployment.yaml",
        "service.yaml",
        "route.yaml",
        "hpa.yaml",
        "pdb.yaml",
    ):
        path = LAB_ROOT / filename
        if path.is_file():
            manifest_text += "\n" + path.read_text(encoding="utf-8")
    for forbidden in (
        "kind: Secret",
        "kind: ClusterRole",
        "kind: ClusterRoleBinding",
        "type: LoadBalancer",
        "type: NodePort",
        "hostPath:",
        "hostNetwork: true",
        "hostPID: true",
        "hostIPC: true",
        "privileged: true",
        "0.0.0.0/0",
        "cluster-" + "admin",
        ":latest",
    ):
        if forbidden in manifest_text:
            errors.append(f"OpenShift manifests contain forbidden pattern: {forbidden}")

    probe = (LAB_ROOT / "probe_server.py").read_text(encoding="utf-8") if (LAB_ROOT / "probe_server.py").is_file() else ""
    for token in ("/health/live", "/health/ready", "/api/info", "405", "404", "class ProbeHandler", "ThreadingHTTPServer"):
        if token not in probe:
            errors.append(f"probe_server.py missing endpoint/behavior token: {token}")
    for forbidden in ("urlopen", "requests", "boto3", "http.client", "CloudExecutionBlocked"):
        if forbidden in probe:
            errors.append(f"probe_server.py contains forbidden outbound/client token: {forbidden}")

    sys.path.insert(0, str(LAB_ROOT / "scripts"))
    try:
        from validate_lab import render_lab, validate_documents
    except Exception as error:
        errors.append(f"validate_lab cannot be imported: {error}")
        return errors
    try:
        docs, rendered = render_lab()
        report = validate_documents(docs, rendered)
    except Exception as error:
        errors.append(f"offline kustomize render/validation failed: {error}")
        return errors
    if not report["passed"]:
        errors.extend(f"OpenShift lab policy: {item}" for item in report["errors"][:20])
    if report.get("resource_count") != 17:
        errors.append(f"expected 17 rendered OpenShift lab resources, got {report.get('resource_count')}")
    if report.get("namespace") != "ecom-openshift-lab":
        errors.append("rendered OpenShift lab namespace mismatch")
    if report.get("cloud_actions") != "NOT EXECUTED" or report.get("cluster_actions") != "NOT EXECUTED":
        errors.append("OpenShift lab report must keep cloud/cluster actions NOT EXECUTED")

    validator = (LAB_ROOT / "scripts" / "validate_lab.py").read_text(encoding="utf-8")
    for token in ("kubectl", "kustomize", "NetworkPolicy", "ResourceQuota", "LimitRange", "RoleBinding", "HorizontalPodAutoscaler", "PodDisruptionBudget", "Route", "DIGEST_IMAGE_RE", "probe_smoke"):
        if token not in validator:
            errors.append(f"validate_lab.py missing guardrail: {token}")
    for forbidden in ("subprocess.run([\"kubectl\", \"apply\"", "\"oc\", \"apply\"", "boto3", "import requests", "from requests"):
        if forbidden in validator:
            errors.append(f"validate_lab.py contains forbidden cluster/cloud call token: {forbidden}")

    readme = (LAB_ROOT / "README.md").read_text(encoding="utf-8")
    for token in ("ECS Fargate remains the primary runtime", "NOT EXECUTED", "teardown", "residual", "zero cost is never claimed", "time-box", "Route", "HPA", "NetworkPolicy", "kubectl kustomize"):
        if token not in readme:
            errors.append(f"OpenShift lab README missing honesty/runbook token: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_57 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 57 |")
            and "57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_57:
        errors.append("service map row 57 registry entry is missing")
    else:
        if "PLANNED" in row_57 or "NOT CREATED" in row_57:
            errors.append("service map row 57 still marks reference 57 as planned/not created")
        if "NOT EXECUTED" not in row_57 and "cluster" not in row_57.lower():
            errors.append("service map row 57 must preserve honest cluster/cloud status")
    for row_number, filename in (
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
    if "reference **`58`**" not in map_text and "reference `58`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 58")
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
    errors.extend(validate_decision_and_manifests())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 57 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, ADR-0022 ECS-primary/OpenShift-optional-isolated decision, "
        "17-resource offline kustomize render and isolation/security/RBAC/NetworkPolicy/quota/Route/HPA/PDB checks, "
        "probe/cloud guards, no cache/state residue, turn record at end, map row 57/rows 56/55/54/53/52/51/51A preserved and pointer 58."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
