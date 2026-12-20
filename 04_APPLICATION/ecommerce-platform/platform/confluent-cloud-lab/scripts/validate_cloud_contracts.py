#!/usr/bin/env python3
"""Validate reference 62 contracts, static Terraform, schema gate, identity and plan."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from confluent_cloud_lab.contracts import load_config, validate_configs
from confluent_cloud_lab.identity import evaluate_identity
from confluent_cloud_lab.network import network_static_errors
from confluent_cloud_lab.planner import build_plan, validate_plan
from confluent_cloud_lab.schema_gate import evaluate_schema_gate
from confluent_cloud_lab.terraform_static import static_terraform_errors


def main() -> int:
    config = load_config()
    contract_errors = validate_configs(config)
    terraform_errors = static_terraform_errors()
    network_errors = network_static_errors(config)
    schema = evaluate_schema_gate(config)
    identity = evaluate_identity(config)
    plan_errors = validate_plan(config, build_plan(config))
    ok = (
        not contract_errors
        and not terraform_errors
        and not network_errors
        and not schema["errors"]
        and not identity["errors"]
        and not plan_errors
    )
    payload = {
        "status": "PASSED" if ok else "FAILED",
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "localOnly": True,
        "contractErrors": contract_errors,
        "terraformStaticErrors": terraform_errors,
        "networkStaticErrors": network_errors,
        "schemaGate": {
            "status": schema["status"],
            "subjectsRegistered": schema["subjectsRegistered"],
            "compatibleCount": schema["compatibleCount"],
            "breakingCount": schema["breakingCount"],
            "errors": schema["errors"],
        },
        "identity": {
            "status": identity["status"],
            "serviceAccountCount": identity["serviceAccountCount"],
            "aclRowCount": identity["aclRowCount"],
            "checksPassed": identity["checksPassed"],
            "checksTotal": identity["checksTotal"],
            "errors": identity["errors"],
        },
        "planErrors": plan_errors,
    }
    if "--json" in sys.argv:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(
            "CONFLUENT CLOUD LAB CONTRACT VALIDATION "
            f"{payload['status']}: contracts={len(contract_errors)} errors, "
            f"terraform_static={len(terraform_errors)} errors, network_static={len(network_errors)} errors, "
            f"schema_subjects={schema['subjectsRegistered']}/21, cases={schema['compatibleCount']} compatible/"
            f"{schema['breakingCount']} breaking, "
            f"identity_checks={identity['checksPassed']}/{identity['checksTotal']}, "
            f"plan={len(plan_errors)} errors; cloud actions NOT EXECUTED."
        )
        for label, errors in (
            ("contract", contract_errors),
            ("terraform", terraform_errors),
            ("network", network_errors),
            ("schema", schema["errors"]),
            ("identity", identity["errors"]),
            ("plan", plan_errors),
        ):
            for error in errors:
                print(f"  {label}: {error}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
