#!/usr/bin/env python3
"""Offline secret, marker and residue scan for the reference 62 cloud lab."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from confluent_cloud_lab.secrets import scan_project


def main() -> int:
    roots = (
        [Path(arg).resolve() for arg in sys.argv[1:]]
        if len(sys.argv) > 1
        else [PROJECT_ROOT.resolve()]
    )
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    findings, scanned = scan_project(
        roots, skip_paths=(Path(__file__).resolve(),)
    )
    if findings:
        print(f"CONFLUENT CLOUD LAB SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"CONFLUENT CLOUD LAB SCAN PASSED: scanned {scanned} text files; no hardcoded secrets, "
        "state/plan/tfvars/backend/cache/log residue, task markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
