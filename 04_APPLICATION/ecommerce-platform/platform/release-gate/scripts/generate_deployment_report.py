#!/usr/bin/env python3
"""Generate and enforce the automated deployment/release report (reference 56).

Evaluates a pipeline evidence bundle with the mandatory policy, includes
GitHub Actions workflow audit by default, writes JSON/Markdown reports and exits
non-zero whenever any required category is FAIL/ SKIPPED / NOT_EXECUTED / missing
or the promotion/report invariants fail. Never marks APPROVED or RELEASED.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from release_gate.gate import evaluate_bundle, load_policy, render_markdown

DEFAULT_WORKFLOWS_DIR = PACKAGE_ROOT.parents[1] / ".github" / "workflows"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate automated deployment/release report gate")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--policy", default=str(PACKAGE_ROOT / "config" / "release_gate_policy.json"))
    parser.add_argument("--stage", choices=["pre-deploy", "final"], default="final")
    parser.add_argument("--workflows-dir", default=str(DEFAULT_WORKFLOWS_DIR))
    parser.add_argument("--allow-test-fixture", action="store_true")
    parser.add_argument("--output-json", default="")
    parser.add_argument("--output-markdown", default="")
    args = parser.parse_args(argv)
    try:
        policy = load_policy(args.policy)
        bundle = json.loads(Path(args.bundle).read_text(encoding="utf-8"))
        report = evaluate_bundle(
            bundle,
            policy=policy,
            stage=args.stage,
            allow_test_fixture=args.allow_test_fixture,
            workflows_dir=Path(args.workflows_dir),
        )
    except Exception as error:
        print(f"deployment report failed to evaluate: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    if args.output_json:
        output_path = Path(args.output_json)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.output_markdown:
        output_path = Path(args.output_markdown)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(render_markdown(report), encoding="utf-8")
    summary = {
        "reference": report["reference"],
        "stage": report["stage"],
        "gate_result": report["gate_result"],
        "deployment_blocked": report["deployment_blocked"],
        "final_release_report": report["final_release_report"],
        "human_approval_required": report["human_approval_required"],
        "release_approval": report["release_approval"],
        "test_fixture_mode": report["test_fixture_mode"],
        "source_bundle_digest": report["source_bundle_digest"],
        "categories": {item["category"]: item["status"] for item in report["categories"]},
        "blocking_reasons": report["blocking_reasons"],
        "workflow_audit_passed": None
        if report["workflow_audit"] is None
        else report["workflow_audit"].get("passed"),
        "cloud_actions": report["cloud_actions"],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if report["gate_result"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
