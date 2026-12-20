#!/usr/bin/env python3
"""Emit the reference 61 qualitative streaming platform comparison.

Scores are teaching judgements from config/platform-comparison.json. They are
not vendor benchmarks, SLAs or prices; no cloud API is called.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from streaming_lab.comparison import evaluate_comparison


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    result = evaluate_comparison(PROJECT_ROOT)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        f"Reference 61 qualitative comparison: platforms={result['platform_count']}; "
        f"passed={result['passed']}; weights_sum={sum(result['weights'].values()):.2f}; "
        f"cloud_actions={result['cloud_actions']}; benchmark_claim={result['benchmark_claim']}; "
        f"price_claim={result['price_claim']}"
    )
    for item in result["ranked"]:
        print(
            f"  {item['rank']}. {item['name']}: weighted_score={item['weighted_score']} "
            f"kafka_api_compatible={item['kafkaApiCompatible']}"
        )
    if result["errors"]:
        for error in result["errors"]:
            print(f"  ERROR: {error}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
