#!/usr/bin/env python3
"""Offline static audit of repository streaming contracts and services.

Reads existing contracts, service outbox/consumer sources and Terraform text;
records honest gaps without editing product code. Never starts a container,
broker, Schema Registry, registries or cloud CLI.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from streaming_lab.catalog import (
    catalog_checks,
    load_checklist,
    validate_sample_events,
)
from streaming_lab.repo_audit import run_audit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    catalog_results = catalog_checks(PROJECT_ROOT)
    audit = run_audit(PROJECT_ROOT)
    samples = validate_sample_events(PROJECT_ROOT)
    checklist = load_checklist(PROJECT_ROOT)
    areas = checklist.get("areas", [])
    items = [item for area in areas for item in area.get("items", [])]
    checklist_ok = (
        len(items) == 16
        and len(areas) == 10
        and all("NOT EXECUTED" in item.get("cloudEvidence", "") for item in items)
    )
    catalog_passed = sum(1 for item in catalog_results if item.passed)
    combined_total = len(catalog_results) + audit["checks_total"]
    combined_passed = catalog_passed + audit["checks_passed"]
    report = {
        "reference": "61",
        "local_only": True,
        "cloud_actions": "NOT EXECUTED",
        "kafka_broker_executed": "NOT EXECUTED",
        "schema_registry_executed": "NOT EXECUTED",
        "confluent_cloud_executed": "NOT EXECUTED",
        "docker_executed": "NOT EXECUTED",
        "terraform_plan_apply_destroy_executed": "NOT EXECUTED",
        "catalog_checks_total": len(catalog_results),
        "catalog_checks_passed": catalog_passed,
        "audit_checks_total": audit["checks_total"],
        "audit_checks_passed": audit["checks_passed"],
        "checks_total": combined_total,
        "checks_passed": combined_passed,
        "passed": combined_passed == combined_total and checklist_ok,
        "checklist": {
            "areas": len(areas),
            "items": len(items),
            "all_cloud_evidence_not_executed": all(
                "NOT EXECUTED" in item.get("cloudEvidence", "") for item in items
            ),
            "ids": [item.get("id") for item in items],
        },
        "catalog_checks": [
            {
                "check_id": item.check_id,
                "passed": item.passed,
                "detail": item.detail,
            }
            for item in catalog_results
        ],
        "audit_checks": audit["checks"],
        "recorded_gaps": audit["recorded_gaps"],
        "sample_events": {
            "events": samples["events"],
            "validated": samples["validated"],
            "subjects": samples["subjects"],
            "errors": samples["errors"],
            "pii_hits": samples["pii_hits"],
        },
        "statuses": {
            "kafka_broker_executed": "NOT EXECUTED",
            "schema_registry_executed": "NOT EXECUTED",
            "confluent_cloud_executed": "NOT EXECUTED",
            "docker_executed": "NOT EXECUTED",
            "cli_commands_executed": "NOT EXECUTED",
            "terraform_plan_apply_destroy": "NOT EXECUTED",
        },
    }
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        f"Reference 61 static streaming contract audit: passed={report['passed']}; "
        f"checks={combined_passed}/{combined_total} "
        f"(catalog {catalog_passed}/{len(catalog_results)}, audit "
        f"{audit['checks_passed']}/{audit['checks_total']}); "
        f"checklist={len(items)} items/{len(areas)} areas; "
        f"sample events={samples['validated']}/{samples['events']}; "
        f"recorded_gaps={len(audit['recorded_gaps'])}; cloud_actions=NOT EXECUTED"
    )
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
