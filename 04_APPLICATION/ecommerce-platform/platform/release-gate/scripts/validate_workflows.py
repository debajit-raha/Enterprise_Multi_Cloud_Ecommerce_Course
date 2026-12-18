#!/usr/bin/env python3
"""Validate GitHub Actions workflows against reference 56 CI/CD policy."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from release_gate.gate import load_policy
from release_gate.workflow_audit import audit_workflows

DEFAULT_WORKFLOWS_DIR = PACKAGE_ROOT.parents[1] / ".github" / "workflows"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit GitHub Actions workflows for reference 56 CI/CD policy")
    parser.add_argument("--workflows-dir", default=str(DEFAULT_WORKFLOWS_DIR))
    parser.add_argument("--policy", default=str(PACKAGE_ROOT / "config" / "release_gate_policy.json"))
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)
    policy = load_policy(args.policy)
    report = audit_workflows(Path(args.workflows_dir), policy=policy)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
