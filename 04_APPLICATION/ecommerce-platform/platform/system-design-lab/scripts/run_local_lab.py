#!/usr/bin/env python3
"""Run reference 60 local loopback scenarios and emit measured evidence.

Starts temporary 127.0.0.1 backend/gateway servers for each scenario; exits
non-zero if any scenario check fails. Never calls AWS, WAF, API Gateway,
ECS, RDS, DynamoDB, Kafka or any external host.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from system_design_lab.scenarios import run_all_scenarios


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--load-config",
        default=str(PROJECT_ROOT / "config" / "load_scenarios.json"),
    )
    parser.add_argument(
        "--policy",
        default=str(PROJECT_ROOT / "config" / "resilience-policy.json"),
    )
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    load_config = json.loads(Path(args.load_config).read_text(encoding="utf-8"))
    policy = json.loads(Path(args.policy).read_text(encoding="utf-8"))
    evidence = run_all_scenarios(load_config, policy)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(evidence, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        f"Reference 60 local loopback lab: {evidence['scenarios_passed']}/"
        f"{evidence['scenario_count']} scenarios passed; cloud_actions="
        f"{evidence['cloud_actions']}; bind_host={evidence['bind_host']}"
    )
    for item in evidence["scenarios"]:
        failed = [check["name"] for check in item["checks"] if not check["passed"]]
        print(
            f"  {item['scenario']}: passed={item['passed']} "
            f"checks={sum(1 for check in item['checks'] if check['passed'])}/"
            f"{len(item['checks'])} failed={failed}"
        )
    return 0 if evidence["overall_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
