#!/usr/bin/env python3
"""Validates PQC crypto inventory labels/evidence and forbids unverified end-to-end claims."""
from pathlib import Path
import sys
import yaml

inventory = yaml.safe_load((Path(__file__).resolve().parent / "crypto_inventory.yaml").read_text())
allowed = set(inventory["labels"])
assert inventory.get("endToEndQuantumSafeClaim") == "NOT_CLAIMED", "End-to-end quantum-safe claim must remain NOT_CLAIMED"
legs = inventory.get("legs", [])
assert legs, "inventory must contain legs"
seen = set()
for leg in legs:
    for field in ("id", "leg", "scope", "mechanism", "label", "evidence"):
        assert leg.get(field), f"{leg.get('id')} missing {field}"
    assert leg["label"] in allowed, f"{leg['id']} invalid label {leg['label']}"
    assert leg["id"] not in seen, f"duplicate leg id {leg['id']}"
    seen.add(leg["id"])
    assert leg["scope"] in {"production", "lab"}, f"{leg['id']} invalid scope"
    if leg["label"] == "PQ_VERIFIED":
        assert leg["scope"] == "lab", f"{leg['id']} production leg cannot be PQ_VERIFIED without deployment evidence"
        assert "verify-pqc-lab.sh" in leg["evidence"], f"{leg['id']} PQ_VERIFIED requires lab script evidence"
production_pq = [leg["id"] for leg in legs if leg["scope"] == "production" and leg["label"] == "PQ_VERIFIED"]
assert not production_pq, f"production legs must not claim PQ_VERIFIED in this slice: {production_pq}"
lab_verified = [leg["id"] for leg in legs if leg["label"] == "PQ_VERIFIED"]
assert len(lab_verified) >= 2, "expected verified hybrid TLS and signature lab legs"
print(f"OK: crypto inventory validated: {len(legs)} legs, labels valid, production PQ_VERIFIED=0, lab PQ_VERIFIED={len(lab_verified)}, end-to-end claim NOT_CLAIMED")
