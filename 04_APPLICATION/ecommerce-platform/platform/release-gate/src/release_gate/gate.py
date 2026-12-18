"""Automated release/deployment report gate (reference 56).

Evaluates a pipeline-executed evidence bundle against the mandatory policy.
Any FAIL, SKIPPED, NOT_EXECUTED, missing, duplicate or malformed mandatory
category marks the report FAILED and blocks deployment. This module never
calls a cloud API and never marks a release APPROVED or RELEASED.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_POLICY_PATH = PACKAGE_ROOT / "config" / "release_gate_policy.json"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
GIT_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
ENVIRONMENT_RE = re.compile(r"^[a-z][a-z0-9-]{2,31}$")
FORBIDDEN_REPORT_STATUSES = {"APPROVED", "RELEASED"}


class GateConfigurationError(ValueError):
    """Raised when the policy or bundle cannot be evaluated safely."""


def load_policy(path: Path | str | None = None) -> dict[str, Any]:
    policy_path = Path(path) if path is not None else DEFAULT_POLICY_PATH
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    if policy.get("schema_version") != 1 or policy.get("reference") != "56":
        raise GateConfigurationError("policy must declare schema_version 1 and reference 56")
    mandatory = policy.get("mandatory_categories", [])
    pre_deploy = policy.get("pre_deploy_categories", [])
    post_deploy = policy.get("post_deploy_categories", [])
    if not mandatory or len(set(mandatory)) != len(mandatory):
        raise GateConfigurationError("mandatory_categories must be a non-empty unique list")
    if set(pre_deploy) | set(post_deploy) != set(mandatory):
        raise GateConfigurationError("pre/post deploy categories must union to mandatory_categories")
    if set(pre_deploy) & set(post_deploy):
        raise GateConfigurationError("pre/post deploy categories must not overlap")
    return policy


def canonical_bundle_digest(bundle: Mapping[str, Any]) -> str:
    encoded = json.dumps(bundle, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def candidate_release_summary(bundle: Mapping[str, Any]) -> dict[str, Any]:
    release = bundle.get("release", {})
    if not isinstance(release, Mapping):
        return {}
    return {
        key: release.get(key)
        for key in (
            "release_id",
            "git_sha",
            "image_digest",
            "environment",
            "created_at",
            "zero_cost_claimed",
            "feature_parity_claimed",
            "cross_cloud_equivalence_claimed",
            "end_to_end_quantum_safe_claimed",
        )
    }


def parse_rfc3339(value: Any, label: str) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError(f"{label} must be an RFC3339 UTC timestamp ending in Z")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"{label} must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _validate_release(bundle: Mapping[str, Any], policy: Mapping[str, Any], blocking: list[str]) -> dict[str, Any]:
    release = bundle.get("release")
    if not isinstance(release, Mapping):
        blocking.append("release metadata object is missing")
        return {}
    release_id = release.get("release_id")
    if not isinstance(release_id, str) or not release_id.strip():
        blocking.append("release.release_id must be a non-empty string")
    git_sha = release.get("git_sha")
    if not isinstance(git_sha, str) or not GIT_SHA_RE.match(git_sha):
        blocking.append("release.git_sha must be a 40-character lowercase commit SHA")
    image_digest = release.get("image_digest")
    if not isinstance(image_digest, str) or not DIGEST_RE.match(image_digest):
        blocking.append("release.image_digest must be an immutable sha256:<64 hex> digest")
    environment = release.get("environment")
    if not isinstance(environment, str) or not ENVIRONMENT_RE.match(environment):
        blocking.append("release.environment must be a bounded lowercase environment name")
    created_at = release.get("created_at")
    try:
        parse_rfc3339(created_at, "release.created_at")
    except ValueError as error:
        blocking.append(str(error))
    for claim_key in policy.get("required_false_claims", []):
        claim_value = release.get(claim_key, bundle.get(claim_key))
        if claim_value is not False:
            blocking.append(f"release.{claim_key} must be explicitly false")
    return dict(release)


def _validate_common_check(check: Mapping[str, Any], category: str, blocking: list[str]) -> dict[str, Any]:
    if check.get("status") != "PASS":
        blocking.append(f"{category} status is {check.get('status')!r}; only PASS is allowed")
    command = check.get("command")
    if not isinstance(command, str) or not command.strip():
        blocking.append(f"{category} command must be a non-empty executed command")
    exit_code = check.get("exit_code")
    if isinstance(exit_code, bool) or exit_code != 0:
        blocking.append(f"{category} exit_code must be integer 0")
    try:
        parse_rfc3339(check.get("executed_at"), f"{category}.executed_at")
    except ValueError as error:
        blocking.append(str(error))
    duration = check.get("duration_seconds")
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or duration < 0:
        blocking.append(f"{category} duration_seconds must be a non-negative finite number")
    digest = check.get("evidence_digest")
    if not isinstance(digest, str) or not SHA256_RE.match(digest):
        blocking.append(f"{category} evidence_digest must be 64 lowercase hex characters")
    details = check.get("details", {})
    if not isinstance(details, Mapping):
        blocking.append(f"{category} details must be an object when present")
        details = {}
    return dict(details)


def _validate_category_details(
    category: str,
    details: Mapping[str, Any],
    release: Mapping[str, Any],
    policy: Mapping[str, Any],
    blocking: list[str],
) -> dict[str, Any]:
    coverage_exceptions: list[dict[str, Any]] = []
    if category == "coverage":
        target = float(policy.get("coverage", {}).get("target_percent", 100.0))
        percent = details.get("business_security_decision_coverage_percent")
        if isinstance(percent, bool) or not isinstance(percent, (int, float)) or not math.isfinite(percent) or percent < 0 or percent > 100:
            blocking.append("coverage check must include numeric business_security_decision_coverage_percent between 0 and 100")
        else:
            exceptions = details.get("documented_exceptions", [])
            if not isinstance(exceptions, list):
                blocking.append("coverage documented_exceptions must be a list")
                exceptions = []
            required_fields = policy.get("coverage", {}).get("exception_required_fields", [])
            if percent < target:
                if not exceptions:
                    blocking.append(
                        f"coverage {percent}% is below target {target}% and no documented per-file exceptions exist"
                    )
                for index, exception in enumerate(exceptions):
                    if not isinstance(exception, Mapping):
                        blocking.append(f"coverage exception {index} must be an object")
                        continue
                    missing = [
                        field for field in required_fields
                        if not isinstance(exception.get(field), str) or not exception.get(field).strip()
                    ]
                    if missing:
                        blocking.append(f"coverage exception {index} missing required fields: {missing}")
                    coverage_exceptions.append(dict(exception))
            elif exceptions:
                # Documented exceptions are allowed even at 100%, but validate them if present.
                required_fields = policy.get("coverage", {}).get("exception_required_fields", [])
                for index, exception in enumerate(exceptions):
                    if not isinstance(exception, Mapping):
                        blocking.append(f"coverage exception {index} must be an object")
                        continue
                    missing = [
                        field for field in required_fields
                        if not isinstance(exception.get(field), str) or not exception.get(field).strip()
                    ]
                    if missing:
                        blocking.append(f"coverage exception {index} missing required fields: {missing}")
                    coverage_exceptions.append(dict(exception))
    elif category == "contract_schema_compatibility":
        if details.get("validated") is not True:
            blocking.append("contract_schema_compatibility details.validated must be true")
    elif category == "security_idor_auth":
        if details.get("security_checks_passed") is not True:
            blocking.append("security_idor_auth details.security_checks_passed must be true")
    elif category == "chaos_failure_injection":
        if details.get("failure_injection_passed") is not True:
            blocking.append("chaos_failure_injection details.failure_injection_passed must be true")
    elif category == "black_box":
        if details.get("black_box_suite_passed") is not True:
            blocking.append("black_box details.black_box_suite_passed must be true")
    elif category == "load_slo":
        if details.get("slo_passed") is not True:
            blocking.append("load_slo details.slo_passed must be true")
        if details.get("cloud_claimed") is True and details.get("environment") != "approved-cloud-lab":
            blocking.append("load_slo cannot claim cloud measurement without approved-cloud-lab evidence")
    elif category == "pqc_label_evidence":
        if details.get("end_to_end_quantum_safe_claim") is not False:
            blocking.append("pqc_label_evidence details.end_to_end_quantum_safe_claim must be false")
        if details.get("production_pq_verified_count") != 0:
            blocking.append("pqc_label_evidence details.production_pq_verified_count must be 0 for the course")
    elif category == "multicloud_portability":
        for key in ("feature_parity_claimed", "cross_cloud_equivalence_claimed"):
            if details.get(key, False) is not False:
                blocking.append(f"multicloud_portability details.{key} must be false")
        if details.get("azure_local_validated") is not True or details.get("gcp_local_validated") is not True:
            blocking.append("multicloud_portability details must record azure_local_validated and gcp_local_validated true")
        if details.get("azure_cloud_actions", "NOT EXECUTED") != "NOT EXECUTED":
            blocking.append("multicloud_portability azure_cloud_actions must be NOT EXECUTED in this local gate")
        if details.get("gcp_cloud_actions", "NOT EXECUTED") != "NOT EXECUTED":
            blocking.append("multicloud_portability gcp_cloud_actions must be NOT EXECUTED in this local gate")
    elif category == "immutable_image_digest_promotion":
        if details.get("immutable") is not True:
            blocking.append("immutable_image_digest_promotion details.immutable must be true")
        if details.get("image_digest") != release.get("image_digest"):
            blocking.append("immutable_image_digest_promotion image_digest must match release.image_digest")
        if details.get("promoted_digest") != release.get("image_digest"):
            blocking.append("immutable_image_digest_promotion promoted_digest must match release.image_digest")
        if details.get("git_sha") != release.get("git_sha"):
            blocking.append("immutable_image_digest_promotion git_sha must match release.git_sha")
        tag = details.get("tag")
        if isinstance(tag, str) and tag.lower() == "latest":
            blocking.append("immutable_image_digest_promotion must not promote mutable latest tag")
        if details.get("mutable_tag_promoted") is True:
            blocking.append("immutable_image_digest_promotion must not promote mutable tags")
    elif category == "deployment_smoke":
        if details.get("image_digest") != release.get("image_digest"):
            blocking.append("deployment_smoke image_digest must match release.image_digest")
        if details.get("environment") != release.get("environment"):
            blocking.append("deployment_smoke environment must match release.environment")
        if details.get("smoke_passed") is not True:
            blocking.append("deployment_smoke details.smoke_passed must be true")
    elif category == "teardown_residual":
        if not isinstance(details.get("owner"), str) or not details["owner"].strip():
            blocking.append("teardown_residual details.owner must be non-empty")
        if details.get("billing_lag_disclosed") is not True:
            blocking.append("teardown_residual details.billing_lag_disclosed must be true")
        if details.get("zero_cost_claimed") is not False:
            blocking.append("teardown_residual details.zero_cost_claimed must be false")
        if details.get("residual_report_present") is not True:
            blocking.append("teardown_residual details.residual_report_present must be true")
    elif category == "rollback_evidence":
        if details.get("rollback_plan_reviewed") is not True:
            blocking.append("rollback_evidence details.rollback_plan_reviewed must be true")
        if details.get("rollback_verified") is not True:
            blocking.append("rollback_evidence details.rollback_verified must be true")
        previous = details.get("previous_image_digest")
        previous_task_definition = details.get("previous_task_definition_arn")
        if isinstance(previous, str) and DIGEST_RE.match(previous):
            if previous == release.get("image_digest"):
                blocking.append("rollback_evidence previous_image_digest must differ from release.image_digest")
        elif not isinstance(previous_task_definition, str) or not previous_task_definition.strip():
            blocking.append(
                "rollback_evidence requires previous_image_digest (immutable sha256) or previous_task_definition_arn"
            )
    return {"coverage_exceptions": coverage_exceptions} if category == "coverage" else {}


def evaluate_bundle(
    bundle: Mapping[str, Any],
    *,
    policy: Mapping[str, Any] | None = None,
    stage: str = "final",
    allow_test_fixture: bool = False,
    workflows_dir: Path | str | None = None,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Evaluate an evidence bundle; returns a deterministic report dict."""

    active_policy = dict(policy) if policy is not None else load_policy()
    if stage not in {"pre-deploy", "final"}:
        raise GateConfigurationError("stage must be 'pre-deploy' or 'final'")
    blocking: list[str] = []
    if not isinstance(bundle, Mapping):
        raise GateConfigurationError("bundle must be a JSON object")
    if bundle.get("schema_version") != 1 or bundle.get("reference") != "56":
        blocking.append("bundle must declare schema_version 1 and reference 56")
    evidence_kind = bundle.get("evidence_kind")
    if evidence_kind == active_policy.get("evidence_kind", "pipeline_executed"):
        fixture_mode = False
    elif evidence_kind == "synthetic_test_fixture" and allow_test_fixture:
        fixture_mode = True
    else:
        fixture_mode = False
        blocking.append(
            "evidence_kind must be 'pipeline_executed'; synthetic/readiness fixtures are not valid release evidence"
        )
    release = _validate_release(bundle, active_policy, blocking)

    mandatory = list(active_policy.get("mandatory_categories", []))
    pre_deploy = list(active_policy.get("pre_deploy_categories", []))
    post_deploy = list(active_policy.get("post_deploy_categories", []))
    required = mandatory if stage == "final" else pre_deploy

    raw_checks = bundle.get("checks")
    checks_by_category: dict[str, Mapping[str, Any]] = {}
    if not isinstance(raw_checks, list) or not raw_checks:
        blocking.append("bundle.checks must be a non-empty list")
        raw_checks = []
    for index, check in enumerate(raw_checks):
        if not isinstance(check, Mapping):
            blocking.append(f"checks[{index}] must be an object")
            continue
        category = check.get("category")
        if not isinstance(category, str) or category not in mandatory:
            blocking.append(f"checks[{index}] has unknown category {category!r}")
            continue
        if category in checks_by_category:
            blocking.append(f"duplicate mandatory category check: {category}")
            continue
        checks_by_category[category] = check

    category_results: list[dict[str, Any]] = []
    coverage_exceptions: list[dict[str, Any]] = []
    for category in mandatory:
        if category not in required:
            if category in checks_by_category:
                check = checks_by_category[category]
                status = check.get("status")
                if status in {"FAIL", "SKIPPED", "NOT_EXECUTED"}:
                    category_results.append(
                        {
                            "category": category,
                            "status": status,
                            "stage_evaluated": False,
                            "note": "post-deploy evidence recorded but not required for pre-deploy gate",
                        }
                    )
                else:
                    category_results.append(
                        {
                            "category": category,
                            "status": status if isinstance(status, str) else "UNKNOWN",
                            "stage_evaluated": False,
                            "note": "post-deploy evidence recorded but final report still required",
                        }
                    )
            else:
                category_results.append(
                    {
                        "category": category,
                        "status": "POST_DEPLOY_PENDING",
                        "stage_evaluated": False,
                        "note": "post-deploy category; final report requires PASS after deployment",
                    }
                )
            continue
        if category not in checks_by_category:
            blocking.append(f"missing mandatory category: {category}")
            category_results.append({"category": category, "status": "MISSING", "stage_evaluated": True})
            continue
        check = checks_by_category[category]
        details = _validate_common_check(check, category, blocking)
        extra = _validate_category_details(category, details, release, active_policy, blocking)
        if extra.get("coverage_exceptions"):
            coverage_exceptions.extend(extra["coverage_exceptions"])
        category_results.append(
            {
                "category": category,
                "status": check.get("status"),
                "stage_evaluated": True,
                "command": check.get("command"),
                "exit_code": check.get("exit_code"),
                "evidence_digest": check.get("evidence_digest"),
            }
        )

    workflow_report: dict[str, Any] | None = None
    if workflows_dir is not None:
        from .workflow_audit import audit_workflows

        workflow_report = audit_workflows(Path(workflows_dir), policy=active_policy)
        if not workflow_report.get("passed"):
            for workflow_error in workflow_report.get("errors", []):
                blocking.append(f"workflow audit: {workflow_error}")

    gate_result = "PASS" if not blocking else "FAILED"
    if gate_result not in {"PASS", "FAILED"} or gate_result in FORBIDDEN_REPORT_STATUSES:
        raise GateConfigurationError("gate produced a forbidden release status")
    report = {
        "schema_version": 1,
        "reference": "56",
        "policy_version": active_policy.get("policy_version"),
        "stage": stage,
        "gate_result": gate_result,
        "deployment_blocked": gate_result != "PASS",
        "final_release_report": stage == "final",
        "human_approval_required": True,
        "release_approval": "NOT_APPROVED_BY_GATE",
        "test_fixture_mode": fixture_mode,
        "generated_at": generated_at
        or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "source_bundle_digest": canonical_bundle_digest(bundle),
        "release": release,
        "required_categories": required,
        "categories": category_results,
        "coverage_exceptions": coverage_exceptions,
        "blocking_reasons": blocking,
        "workflow_audit": workflow_report,
        "cloud_actions": "NOT EXECUTED",
        "notes": [
            "PASS means gate checks passed; human approval is still required before any deployment.",
            "This gate never marks APPROVED or RELEASED.",
            "Cloud deployment/teardown is not executed by this local gate.",
        ],
    }
    return report


def render_markdown(report: Mapping[str, Any]) -> str:
    lines = [
        f"# Deployment Report — Reference {report.get('reference')} — {report.get('gate_result')}",
        "",
        f"- Stage: `{report.get('stage')}`",
        f"- Gate result: **{report.get('gate_result')}**",
        f"- Deployment blocked: **{report.get('deployment_blocked')}**",
        f"- Final release report: `{report.get('final_release_report')}`",
        f"- Human approval required: `{report.get('human_approval_required')}` (gate never approves/releases)",
        f"- Release approval: `{report.get('release_approval')}`",
        f"- Test fixture mode: `{report.get('test_fixture_mode')}`",
        f"- Source bundle digest: `{report.get('source_bundle_digest')}`",
        f"- Cloud actions: `{report.get('cloud_actions')}`",
        "",
        "## Release metadata",
        "",
    ]
    release = report.get("release", {})
    for key in ("release_id", "git_sha", "image_digest", "environment", "created_at"):
        lines.append(f"- `{key}`: `{release.get(key)}`")
    lines.extend(["", "## Mandatory categories", "", "| Category | Status | Evaluated in stage | Evidence digest |", "|---|---|---|---|"])
    for item in report.get("categories", []):
        lines.append(
            f"| `{item.get('category')}` | `{item.get('status')}` | `{item.get('stage_evaluated')}` | `{item.get('evidence_digest', 'n/a')}` |"
        )
    lines.extend(["", "## Blocking reasons", ""])
    reasons = report.get("blocking_reasons", [])
    if reasons:
        for reason in reasons:
            lines.append(f"- {reason}")
    else:
        lines.append("- None")
    lines.extend(["", "## Coverage exceptions", ""])
    exceptions = report.get("coverage_exceptions", [])
    if exceptions:
        for exception in exceptions:
            lines.append(
                "- `{file}`: {reason} (approved_by={approved_by}, approval_reference={approval_reference})".format(
                    file=exception.get("file"),
                    reason=exception.get("reason"),
                    approved_by=exception.get("approved_by"),
                    approval_reference=exception.get("approval_reference"),
                )
            )
    else:
        lines.append("- None")
    lines.extend(["", "## Workflow audit", ""])
    audit = report.get("workflow_audit")
    if audit is None:
        lines.append("- Not included in this evaluation.")
    else:
        lines.append(f"- Passed: `{audit.get('passed')}`")
        for error in audit.get("errors", []):
            lines.append(f"- Error: {error}")
    lines.extend(
        [
            "",
            "> Gate result is automated evidence validation only. It never marks a release APPROVED or RELEASED; a human must review the report and approve the protected deployment environment.",
            "",
        ]
    )
    return "\n".join(lines)
