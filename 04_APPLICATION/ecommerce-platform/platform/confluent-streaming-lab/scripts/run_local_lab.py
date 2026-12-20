#!/usr/bin/env python3
"""Run reference 61 in-process streaming lab scenarios and emit evidence.

Every scenario is deterministic and in memory: no Docker container, Kafka
broker, Schema Registry, Confluent Cloud or AWS API is started or contacted.
Exits non-zero if any scenario check fails.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from streaming_lab.scenarios import run_all_scenarios


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    evidence = run_all_scenarios(PROJECT_ROOT)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(evidence, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        f"Reference 61 local streaming lab: {evidence['scenarios_passed']}/"
        f"{evidence['scenario_count']} scenarios passed; checks="
        f"{evidence['checks_passed']}/{evidence['checks_total']}; "
        f"cloud_actions={evidence['cloud_actions']}; "
        f"kafka_broker_executed={evidence['kafka_broker_executed']}; "
        f"schema_registry_executed={evidence['schema_registry_executed']}"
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
