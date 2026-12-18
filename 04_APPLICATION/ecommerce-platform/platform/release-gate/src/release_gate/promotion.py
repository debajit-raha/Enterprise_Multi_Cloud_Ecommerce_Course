"""Promotion consistency checks shared by release gate/deploy scripts.

Pure local validation; never calls AWS/GCP/Azure or deploys anything.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .gate import candidate_release_summary, canonical_bundle_digest


def verify_promotion(
    bundle_path: Path,
    report_path: Path,
    *,
    expected_sha: str,
    expected_digest: str,
    expected_environment: str,
) -> tuple[bool, dict[str, Any], list[str]]:
    errors: list[str] = []
    try:
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return False, {}, [f"bundle cannot be read: {error}"]
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return False, {}, [f"report cannot be read: {error}"]
    if not isinstance(bundle, dict) or not isinstance(report, dict):
        return False, {}, ["bundle and report must be JSON objects"]
    if bundle.get("evidence_kind") != "pipeline_executed":
        errors.append("bundle evidence_kind must be pipeline_executed")
    if report.get("test_fixture_mode") is not False:
        errors.append("report must not be in synthetic test fixture mode")
    if report.get("gate_result") != "PASS" or report.get("deployment_blocked") is not False:
        errors.append("pre-deploy gate report must be PASS with deployment_blocked false")
    if report.get("stage") != "pre-deploy":
        errors.append("deployment promotion requires a pre-deploy stage report")
    if report.get("human_approval_required") is not True:
        errors.append("report must preserve human_approval_required true")
    if report.get("release_approval") == "APPROVED_BY_GATE":
        errors.append("gate must never mark release approved")
    expected_bundle_digest = canonical_bundle_digest(bundle)
    if report.get("source_bundle_digest") != expected_bundle_digest:
        errors.append("report source_bundle_digest does not match bundle contents")
    release = bundle.get("release", {})
    if not isinstance(release, dict):
        errors.append("bundle release metadata missing")
        release = {}
    if release.get("git_sha") != expected_sha:
        errors.append("bundle release.git_sha does not match expected git SHA")
    if release.get("image_digest") != expected_digest:
        errors.append("bundle release.image_digest does not match expected immutable digest")
    if release.get("environment") != expected_environment:
        errors.append("bundle release.environment does not match expected environment")
    report_release = report.get("release", {})
    if not isinstance(report_release, dict):
        errors.append("report release metadata missing")
        report_release = {}
    if report_release.get("git_sha") != expected_sha:
        errors.append("report release.git_sha does not match expected git SHA")
    if report_release.get("image_digest") != expected_digest:
        errors.append("report release.image_digest does not match expected immutable digest")
    summary = {
        "promotion_verified": not errors,
        "bundle_digest": expected_bundle_digest,
        "release": candidate_release_summary(bundle),
        "cloud_actions": "NOT EXECUTED",
    }
    return not errors, summary, errors
