#!/usr/bin/env python3
"""Run deterministic reference 62 offline scenarios and static audit; never executes cloud commands."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from confluent_cloud_lab.audit import run_static_audit
from confluent_cloud_lab.contracts import load_config
from confluent_cloud_lab.planner import build_plan
from confluent_cloud_lab.scenarios import run_all_scenarios


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Reference 62 offline scenario/plan runner")
    parser.add_argument("--plan", action="store_true", help="emit the plan-only command templates")
    parser.add_argument("--json", action="store_true", help="emit full JSON results")
    args = parser.parse_args(argv)
    config = load_config()

    if args.plan:
        plan = build_plan(config)
        print(json.dumps(plan, indent=2, sort_keys=True))
        return 0

    scenarios = run_all_scenarios(config)
    audit = run_static_audit(config)
    ok = scenarios["status"] == "PASSED" and audit["status"] == "PASSED"
    payload = {
        "status": "PASSED" if ok else "FAILED",
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "localOnly": True,
        "scenarios": {
            "status": scenarios["status"],
            "scenarioCount": scenarios["scenarioCount"],
            "checksPassed": scenarios["checksPassed"],
            "checksTotal": scenarios["checksTotal"],
            "details": scenarios["scenarios"],
        },
        "audit": audit,
    }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(
            "CONFLUENT CLOUD LAB OFFLINE RUNNER "
            f"{payload['status']}: {scenarios['scenarioCount']} scenarios, "
            f"{scenarios['checksPassed']}/{scenarios['checksTotal']} scenario checks passed; "
            f"static audit {audit['passedCount']}/{audit['checkCount']} checks passed; "
            f"{len(audit['recordedGaps'])} recorded gaps; cloud actions NOT EXECUTED."
        )
        for scenario in scenarios["scenarios"]:
            marker = "OK" if scenario["passed"] else "FAIL"
            print(
                f"  [{marker}] {scenario['name']}: "
                f"{scenario['checksPassed']}/{scenario['checksTotal']} checks"
            )
            for failure in scenario["failures"]:
                print(f"    - {failure['check']}: {failure['detail']}", file=sys.stderr)
        for check in audit["checks"]:
            if not check["passed"]:
                print(f"  audit failure [{check['id']}]: {check['detail']}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
