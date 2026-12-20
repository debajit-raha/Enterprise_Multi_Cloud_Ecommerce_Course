"""Resolved package and repository paths used by the offline lab."""

from __future__ import annotations

from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
PLATFORM_ROOT = PACKAGE_ROOT.parents[1]
CONTRACTS_ROOT = PLATFORM_ROOT / "contracts"
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
STREAMING_LAB_ROOT = PACKAGE_ROOT.parent / "confluent-streaming-lab"
DOCS_ROOT = PLATFORM_ROOT / "docs"
