#!/usr/bin/env python3
"""Assumption-based RDS/DynamoDB/Kafka capacity review for reference 60.

Reads fixtures/capacity_review.json and computes explicit arithmetic only.
No AWS API, RDS/DynamoDB measurement, Kafka broker, benchmark or cost quote.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from system_design_lab.capacity import (
    calculate_dynamodb_capacity,
    calculate_kafka_lag_plan,
    calculate_rds_pool_budget,
)


def build_report(fixture: dict[str, Any]) -> dict[str, Any]:
    status = str(fixture.get("status", ""))
    if fixture.get("reference") != "60" or fixture.get("schema_version") != 1:
        raise ValueError("capacity fixture must declare reference 60 schema_version 1")
    if fixture.get("cloud_actions") != "NOT EXECUTED":
        raise ValueError("capacity fixture cloud_actions must be NOT EXECUTED")
    if "NOT A CLOUD BENCHMARK" not in status:
        raise ValueError("capacity fixture must state NOT A CLOUD BENCHMARK")

    rds = calculate_rds_pool_budget(**fixture["rds_review"])
    dynamo = calculate_dynamodb_capacity(**fixture["dynamodb_review"])
    kafka = calculate_kafka_lag_plan(**fixture["kafka_review"])
    planning_warnings: list[str] = []
    planning_warnings.extend(rds.warnings)
    planning_warnings.extend(dynamo.notes)
    planning_warnings.extend(kafka.notes)
    return {
        "reference": "60",
        "schema_version": 1,
        "status": fixture["status"],
        "assumption_based_only": True,
        "cloud_actions": "NOT EXECUTED",
        "aws_rds_measured": "NOT EXECUTED",
        "aws_dynamodb_measured": "NOT EXECUTED",
        "kafka_broker_executed": "NOT EXECUTED",
        "rds_review": asdict(rds),
        "dynamodb_review": asdict(dynamo),
        "kafka_review": asdict(kafka),
        "planning_warnings": planning_warnings,
        "passed_as_planning_review": (
            rds.feasible
            and not rds.configured_within_budget
            and dynamo.hot_partition_risk
            and kafka.effective_consumers <= kafka.partitions
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixture",
        default=str(PROJECT_ROOT / "fixtures" / "capacity_review.json"),
    )
    parser.add_argument("--output", default="")
    args = parser.parse_args()
    fixture = json.loads(Path(args.fixture).read_text(encoding="utf-8"))
    report = build_report(fixture)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        "Reference 60 assumption-based capacity review: "
        f"rds_per_service_max_pool={report['rds_review']['per_service_max_pool']} "
        f"configured_hikari={report['rds_review']['configured_hikari_max_pool']} "
        f"configured_within_budget={report['rds_review']['configured_within_budget']}; "
        f"dynamodb_provisioned_rcu={report['dynamodb_review']['provisioned_rcu']} "
        f"provisioned_wcu={report['dynamodb_review']['provisioned_wcu']} "
        f"hot_partition_risk={report['dynamodb_review']['hot_partition_risk']}; "
        f"kafka_effective_consumers={report['kafka_review']['effective_consumers']}/"
        f"{report['kafka_review']['requested_consumer_slots']} "
        f"batches_to_drain={report['kafka_review']['batches_to_drain_target_lag']} "
        f"optimistic_drain_seconds={report['kafka_review']['optimistic_drain_seconds']} "
        f"cloud_actions={report['cloud_actions']}"
    )
    for warning in report["planning_warnings"]:
        print(f"  NOTE: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
