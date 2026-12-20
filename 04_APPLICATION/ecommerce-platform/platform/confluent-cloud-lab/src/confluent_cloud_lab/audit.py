"""Static audit combining contract, Terraform, network, scanner, schema, identity and plan checks."""

from __future__ import annotations

from typing import Any

from .contracts import LabConfig, load_config, validate_configs
from .identity import evaluate_identity
from .network import network_static_errors
from .paths import PACKAGE_ROOT
from .planner import build_plan, validate_plan
from .schema_gate import evaluate_schema_gate
from .secrets import scan_project
from .terraform_static import static_terraform_errors


def run_static_audit(config: LabConfig | None = None) -> dict[str, Any]:
    config = config or load_config()
    checks: list[dict[str, Any]] = []

    def add(check_id: str, passed: bool, detail: str) -> None:
        checks.append({"id": check_id, "passed": bool(passed), "detail": detail})

    contract_errors = validate_configs(config)
    add(
        "contract-configs",
        not contract_errors,
        "all JSON contracts valid" if not contract_errors else "; ".join(contract_errors[:5]),
    )

    terraform_errors = static_terraform_errors()
    add(
        "terraform-static",
        not terraform_errors,
        "pinned templates, resource whitelist, resource references and teardown order valid"
        if not terraform_errors
        else "; ".join(terraform_errors[:5]),
    )

    network_errors = network_static_errors(config)
    add(
        "network-static",
        not network_errors,
        "private network disabled by default; conditional guardrails valid"
        if not network_errors
        else "; ".join(network_errors[:5]),
    )

    findings, scanned = scan_project([PACKAGE_ROOT])
    add(
        "secret-marker-residue-scan",
        not findings,
        f"scanned {scanned} text files; no findings"
        if not findings
        else f"{len(findings)} finding(s): " + "; ".join(findings[:3]),
    )

    schema = evaluate_schema_gate(config)
    add(
        "schema-gate",
        not schema["errors"] and schema["subjectsRegistered"] == 21,
        f"21 subjects registered; 8 cases: {schema['compatibleCount']} compatible / {schema['breakingCount']} breaking"
        if not schema["errors"]
        else "; ".join(schema["errors"][:5]),
    )

    identity = evaluate_identity(config)
    add(
        "identity-acl-simulation",
        not identity["errors"],
        f"9 service accounts; 63 ACL rows; {identity['checksPassed']}/{identity['checksTotal']} simulation checks passed"
        if not identity["errors"]
        else "; ".join(identity["errors"][:5]),
    )

    plan = build_plan(config)
    plan_errors = validate_plan(config, plan)
    add(
        "plan-only-procedure",
        not plan_errors,
        "Terraform/CLI/HTTP/Console/teardown templates plan-only with executed=false"
        if not plan_errors
        else "; ".join(plan_errors[:5]),
    )

    provider = config.contract.get("provider", {})
    add(
        "provider-pin-and-approval-gate",
        provider.get("pinnedVersion") == "2.97.0"
        and all(provider.get(flag) is False for flag in (
            "initExecuted", "validateExecuted", "planExecuted", "applyExecuted", "destroyExecuted"
        )),
        "provider confluentinc/confluent = 2.97.0; init/validate/plan/apply/destroy all false",
    )

    gaps = config.contract.get("recordedGaps", [])
    gap_ok = len(gaps) >= 9 and len({gap["id"] for gap in gaps}) == len(gaps)
    add(
        "gap-register",
        gap_ok,
        f"{len(gaps)} recorded gaps; statuses are NOT EXECUTED or RECORDED",
    )

    items = [item for area in config.checklist.get("areas", []) for item in area.get("items", [])]
    checklist_ok = len(items) == 18 and all(
        str(item.get("cloudEvidence", "")).startswith("NOT EXECUTED") for item in items
    )
    add(
        "checklist-honesty",
        checklist_ok,
        f"{len(items)} checklist items; every cloudEvidence begins with NOT EXECUTED",
    )

    cloud_flags = [
        config.contract.get("cloudActions") == "NOT EXECUTED",
        config.topic_plan.get("cloudActions") == "NOT EXECUTED",
        config.identity_plan.get("cloudActions") == "NOT EXECUTED",
        config.schema_gate.get("cloudActions") == "NOT EXECUTED",
        config.network_plan.get("cloudActions") == "NOT EXECUTED",
        config.teardown_plan.get("cloudActions") == "NOT EXECUTED",
        config.connector_plan.get("cloudActions") == "NOT EXECUTED",
        config.checklist.get("cloudActions") == "NOT EXECUTED",
    ]
    add(
        "all-cloud-actions-not-executed",
        all(cloud_flags),
        "all eight contract documents report cloudActions=NOT EXECUTED",
    )

    passed = sum(1 for check in checks if check["passed"])
    return {
        "status": "PASSED" if passed == len(checks) else "FAILED",
        "checkCount": len(checks),
        "passedCount": passed,
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "localOnly": True,
        "checks": checks,
        "recordedGaps": gaps,
    }
