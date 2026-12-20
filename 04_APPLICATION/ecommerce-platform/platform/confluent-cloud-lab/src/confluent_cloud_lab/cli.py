"""Small command-line interface for local/offline reference 62 checks."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .audit import run_static_audit
from .contracts import load_config, validate_configs
from .planner import build_plan, validate_plan
from .scenarios import run_all_scenarios


def _print_json(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Reference 62 offline Confluent Cloud lab tools")
    parser.add_argument(
        "command",
        choices=["status", "contracts", "plan", "scenarios", "audit"],
        nargs="?",
        default="status",
    )
    args = parser.parse_args(argv)
    config = load_config()

    if args.command == "contracts":
        errors = validate_configs(config)
        _print_json({
            "status": "PASSED" if not errors else "FAILED",
            "errors": errors,
            "cloudActions": "NOT EXECUTED",
            "executed": False,
        })
        return 0 if not errors else 1
    if args.command == "plan":
        plan = build_plan(config)
        errors = validate_plan(config, plan)
        _print_json({"status": "PASSED" if not errors else "FAILED", "errors": errors, "plan": plan})
        return 0 if not errors else 1
    if args.command == "scenarios":
        result = run_all_scenarios(config)
        _print_json(result)
        return 0 if result["status"] == "PASSED" else 1
    if args.command == "audit":
        result = run_static_audit(config)
        _print_json(result)
        return 0 if result["status"] == "PASSED" else 1

    contract_errors = validate_configs(config)
    scenarios = run_all_scenarios(config)
    audit = run_static_audit(config)
    plan_errors = validate_plan(config, build_plan(config))
    ok = not contract_errors and scenarios["status"] == "PASSED" and audit["status"] == "PASSED" and not plan_errors
    payload = {
        "reference": "62",
        "status": "PASSED" if ok else "FAILED",
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "localOnly": True,
        "contractErrors": contract_errors,
        "scenarios": {
            "status": scenarios["status"],
            "scenarioCount": scenarios["scenarioCount"],
            "checksPassed": scenarios["checksPassed"],
            "checksTotal": scenarios["checksTotal"],
        },
        "audit": {
            "status": audit["status"],
            "checkCount": audit["checkCount"],
            "passedCount": audit["passedCount"],
            "recordedGapCount": len(audit["recordedGaps"]),
        },
        "planErrors": plan_errors,
    }
    _print_json(payload)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
