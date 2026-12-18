#!/usr/bin/env python3
"""Verify release evidence/report promotion consistency before any deployment."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from release_gate.promotion import verify_promotion


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify release promotion consistency")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--expected-sha", required=True)
    parser.add_argument("--expected-digest", required=True)
    parser.add_argument("--expected-environment", default="aws-dev")
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)
    passed, summary, errors = verify_promotion(
        Path(args.bundle),
        Path(args.report),
        expected_sha=args.expected_sha,
        expected_digest=args.expected_digest,
        expected_environment=args.expected_environment,
    )
    payload = {"passed": passed, "errors": errors, "summary": summary}
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
