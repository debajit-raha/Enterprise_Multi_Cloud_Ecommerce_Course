#!/usr/bin/env python3
"""Read-only planner for reference 59 HashiCorp certification drill command plans.

Loads drills/*.json and prints steps, verification points, negative/revocation
drills, teardown/residual checks and UI/CLI navigation. It never executes a
command, starts Docker, invokes a HashiCorp binary, calls a cloud API or writes
runtime state.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

LAB_ROOT = Path(__file__).resolve().parent.parent
DRILLS_DIR = LAB_ROOT / "drills"
PRODUCTS = ("vault", "consul", "packer", "boundary", "nomad")
STATUS_LINE = "PRODUCT BINARIES / DOCKER / PACKER BUILD / PRODUCT RUNTIME / CLOUD ACTIONS: NOT EXECUTED"


def load_drill(product: str) -> dict[str, Any]:
    if product not in PRODUCTS:
        raise ValueError(f"unknown product: {product}")
    path = DRILLS_DIR / f"{product}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("status") != "NOT EXECUTED" or data.get("local_only") is not True:
        raise ValueError(f"drill {product} must remain explicit NOT EXECUTED local-only")
    return data


def build_plan(product: str | None = None) -> dict[str, Any]:
    selected = [product] if product else list(PRODUCTS)
    products = []
    for name in selected:
        drill = load_drill(name)
        products.append({
            "product": name,
            "title": drill["title"],
            "status": drill["status"],
            "local_only": drill["local_only"],
            "official_exam_version": drill["official_exam_version"],
            "time_box_minutes": drill["time_box_minutes"],
            "prerequisites": drill["prerequisites"],
            "domains": drill["domains"],
            "steps": [
                {
                    "id": step["id"],
                    "goal": step["goal"],
                    "commands": step["commands"],
                    "expected": step["expected"],
                }
                for step in drill["steps"]
            ],
            "negative_drills": [
                {
                    "id": item["id"],
                    "goal": item["goal"],
                    "commands": item["commands"],
                    "expected": item["expected"],
                }
                for item in drill["negative_drills"]
            ],
            "revocation_and_teardown": drill["revocation_and_teardown"],
            "residual_checks": drill["residual_checks"],
            "ui_cli_navigation": drill["ui_cli_navigation"],
            "honest_limits": drill["honest_limits"],
        })
    return {
        "reference": "59",
        "status": "NOT EXECUTED",
        "local_only": True,
        "execution_performed": False,
        "warning": STATUS_LINE,
        "official_source_verification": "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
        "products": products,
    }


def format_text(plan: dict[str, Any]) -> str:
    lines = [
        f"Reference {plan['reference']} HashiCorp certification drill plan",
        "STATUS: LOCAL/OFFLINE COMMAND PLAN ONLY — NOT EXECUTED",
        f"Execution performed: {str(plan['execution_performed']).lower()}",
        f"Official exam/product versions: {plan['official_source_verification']}",
        plan["warning"],
        "",
    ]
    for item in plan["products"]:
        lines.extend([
            f"=== {item['product'].upper()} — {item['title']} ===",
            f"Status: {item['status']} | Local only: {str(item['local_only']).lower()} | Time-box: {item['time_box_minutes']} minutes",
            "Prerequisites:",
        ])
        lines.extend(f"  - {entry}" for entry in item["prerequisites"])
        lines.append("Practice domains:")
        lines.extend(f"  - {entry}" for entry in item["domains"])
        lines.append("Hands-on steps (plan only; run later only in an approved disposable local lab):")
        for step in item["steps"]:
            lines.append(f"  [{step['id']}] {step['goal']}")
            for command in step["commands"]:
                lines.append(f"      $ {command}")
            lines.append(f"      Expected: {step['expected']}")
        lines.append("Negative / failure / revocation drills:")
        for step in item["negative_drills"]:
            lines.append(f"  [{step['id']}] {step['goal']}")
            for command in step["commands"]:
                lines.append(f"      $ {command}")
            lines.append(f"      Expected: {step['expected']}")
        lines.append("Revocation and teardown:")
        for step in item["revocation_and_teardown"]:
            lines.append(f"  - {step['step']}")
            for command in step["commands"]:
                lines.append(f"      $ {command}")
            lines.append(f"      Expected: {step['expected']}")
        lines.append("Residual checks:")
        lines.extend(f"  - {entry}" for entry in item["residual_checks"])
        lines.append("UI / CLI navigation:")
        lines.extend(f"  - {entry}" for entry in item["ui_cli_navigation"])
        lines.append("Honest limits:")
        lines.extend(f"  - {entry}" for entry in item["honest_limits"])
        lines.append("")
    lines.append(plan["warning"])
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Print reference 59 certification drill plans without executing anything.")
    parser.add_argument("--product", choices=PRODUCTS, help="Limit plan to one product.")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format.")
    args = parser.parse_args()
    plan = build_plan(args.product)
    if args.format == "json":
        print(json.dumps(plan, indent=2, sort_keys=True))
    else:
        print(format_text(plan), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
