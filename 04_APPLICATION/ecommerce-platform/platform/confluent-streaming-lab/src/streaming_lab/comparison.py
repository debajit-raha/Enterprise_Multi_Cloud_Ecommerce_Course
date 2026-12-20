"""Qualitative streaming platform comparison scoring.

Scores come from config/platform-comparison.json and are teaching judgements
for this ecommerce event platform. They are not vendor benchmarks, SLAs or
price quotes, and no cloud API is called.
"""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from .catalog import PACKAGE_ROOT, load_comparison


def evaluate_comparison(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_comparison(package_root)
    weights: dict[str, float] = config["weights"]
    errors: list[str] = []
    if abs(sum(weights.values()) - 1.0) > 1e-9:
        errors.append(f"weights must sum to 1.0, got {sum(weights.values())}")
    for dimension, weight in weights.items():
        if weight < 0:
            errors.append(f"weight {dimension} must be non-negative")
    results: list[dict[str, Any]] = []
    for platform in config["platforms"]:
        scores = platform.get("scores", {})
        missing = sorted(set(weights) - set(scores))
        if missing:
            errors.append(f"{platform['id']}: missing scores {missing}")
            continue
        invalid = {
            key: value
            for key, value in scores.items()
            if not isinstance(value, int) or value < 1 or value > 5
        }
        if invalid:
            errors.append(f"{platform['id']}: scores outside 1-5: {invalid}")
        weighted = sum(scores[dimension] * weights[dimension] for dimension in weights)
        item = copy.deepcopy(platform)
        item["weighted_score"] = round(weighted, 2)
        results.append(item)
    if len({item["id"] for item in results}) != len(results):
        errors.append("duplicate platform id")
    ranked = sorted(results, key=lambda item: (-item["weighted_score"], item["name"]))
    for rank, item in enumerate(ranked, start=1):
        item["rank"] = rank
    warnings = config.get("nonEquivalenceWarnings", [])
    if len(warnings) < 5:
        errors.append("expected at least five non-equivalence warnings")
    if not config.get("decisionGuide"):
        errors.append("decision guide missing")
    kafka_compatible = [item["id"] for item in ranked if item["kafkaApiCompatible"]]
    if "apache-kafka" not in kafka_compatible or "confluent-cloud" not in kafka_compatible:
        errors.append("Kafka-compatible set must include apache-kafka and confluent-cloud")
    return {
        "scope": "qualitative-teaching-comparison",
        "cloud_actions": "NOT EXECUTED",
        "benchmark_claim": False,
        "price_claim": False,
        "platform_count": len(ranked),
        "dimensions": sorted(weights),
        "weights": weights,
        "ranked": ranked,
        "non_equivalence_warnings": warnings,
        "decision_guide": config["decisionGuide"],
        "kafka_api_compatible_platforms": kafka_compatible,
        "errors": errors,
        "passed": not errors,
    }
