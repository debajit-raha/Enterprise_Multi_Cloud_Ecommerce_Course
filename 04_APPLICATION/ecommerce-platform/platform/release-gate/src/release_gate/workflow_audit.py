"""Static GitHub Actions workflow audit for reference 56.

Checks pinned action commit SHAs, no static AWS credentials, OIDC federation,
manual protected environment usage, artifact/report promotion, post-deploy
verification and rollback wiring. It never executes a workflow or cloud call.
Uses PyYAML (6.x) for real YAML parsing plus raw-text checks for forbidden tokens.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterator, Mapping

from .gate import load_policy

PINNED_PATTERN = re.compile(r"^[^@]+@[0-9a-f]{40}$")


def _iter_uses(node: Any) -> Iterator[str]:
    if isinstance(node, Mapping):
        for key, value in node.items():
            if key == "uses" and isinstance(value, str):
                yield value
            else:
                yield from _iter_uses(value)
    elif isinstance(node, list):
        for item in node:
            yield from _iter_uses(item)


def _permissions_include(permissions: Any, key: str, value: str) -> bool:
    if isinstance(permissions, Mapping):
        return permissions.get(key) == value
    return False


def audit_workflows(workflows_dir: Path | str, *, policy: Mapping[str, Any] | None = None) -> dict[str, Any]:
    try:
        import yaml
    except ImportError as error:  # pragma: no cover - environment dependency guard
        raise RuntimeError("PyYAML is required for workflow audit (pin pyyaml==6.0.3)") from error
    active_policy = dict(policy) if policy is not None else load_policy()
    workflow_policy = active_policy.get("workflow_policy", {})
    root = Path(workflows_dir)
    errors: list[str] = []
    if not root.is_dir():
        return {"passed": False, "errors": [f"workflow directory missing: {root}"], "workflows": []}
    files = sorted(path for path in root.iterdir() if path.is_file() and path.suffix in {".yml", ".yaml"})
    by_name = {path.name: path for path in files}
    required = workflow_policy.get("required_workflows", [])
    for name in required:
        if name not in by_name:
            errors.append(f"missing required workflow: {name}")
    pinned_pattern = re.compile(workflow_policy.get("pinned_action_pattern", "^[^@]+@[0-9a-f]{40}$"))
    forbidden_tokens = workflow_policy.get("forbidden_raw_tokens", [])
    release_tokens = workflow_policy.get("release_workflow_required_tokens", [])
    summary: list[dict[str, Any]] = []
    for path in files:
        raw = path.read_text(encoding="utf-8")
        try:
            data = yaml.safe_load(raw)
        except yaml.YAMLError as error:
            errors.append(f"{path.name}: invalid YAML: {error}")
            continue
        if not isinstance(data, Mapping):
            errors.append(f"{path.name}: workflow root must be a mapping")
            continue
        action_refs: list[str] = []
        for ref in _iter_uses(data):
            action_refs.append(ref)
            if ref.startswith("./"):
                continue
            if not pinned_pattern.match(ref):
                errors.append(f"{path.name}: action is not pinned to a 40-char commit SHA: {ref}")
        for token in forbidden_tokens:
            if token in raw:
                errors.append(f"{path.name}: forbidden static credential/unsafe token found: {token}")
        job_entries = data.get("jobs", {})
        if not isinstance(job_entries, Mapping) or not job_entries:
            errors.append(f"{path.name}: jobs must be a non-empty mapping")
            job_entries = {}
        summary.append(
            {
                "file": path.name,
                "actions": action_refs,
                "jobs": sorted(str(name) for name in job_entries.keys()),
            }
        )

    release_path = by_name.get("release-deploy.yml")
    if release_path is not None:
        raw = release_path.read_text(encoding="utf-8")
        try:
            release_data = yaml.safe_load(raw)
        except yaml.YAMLError:
            release_data = None
        for token in release_tokens:
            if token not in raw:
                errors.append(f"release-deploy.yml missing required token: {token}")
        if "if: failure()" not in raw and "if: ${{ failure() }}" not in raw:
            errors.append("release-deploy.yml must wire explicit failure rollback step")
        if "rollback" not in raw.lower():
            errors.append("release-deploy.yml missing rollback wiring")
        if isinstance(release_data, Mapping):
            jobs = release_data.get("jobs", {})
            if isinstance(jobs, Mapping):
                has_protected_environment_job = False
                has_oidc_job = False
                has_artifact_job = False
                for job_name, job in jobs.items():
                    if not isinstance(job, Mapping):
                        continue
                    permissions = job.get("permissions", release_data.get("permissions"))
                    env_config = job.get("environment")
                    steps = job.get("steps", [])
                    uses = list(_iter_uses(steps))
                    if uses and any(ref.startswith("actions/upload-artifact@") or ref.startswith("actions/download-artifact@") for ref in uses):
                        has_artifact_job = True
                    if env_config:
                        has_protected_environment_job = True
                        if not job.get("needs"):
                            errors.append(f"release-deploy.yml job {job_name} uses environment without gate dependency")
                        if not _permissions_include(permissions, "id-token", "write") and not _permissions_include(
                            release_data.get("permissions"), "id-token", "write"
                        ):
                            errors.append(f"release-deploy.yml job {job_name} missing id-token: write permission")
                        aws_steps = [
                            step for step in steps
                            if isinstance(step, Mapping)
                            and isinstance(step.get("uses"), str)
                            and step["uses"].startswith("aws-actions/configure-aws-credentials@")
                        ]
                        if not aws_steps:
                            errors.append(f"release-deploy.yml job {job_name} missing configure-aws-credentials step")
                        for step in aws_steps:
                            with_config = step.get("with", {})
                            if not isinstance(with_config, Mapping):
                                errors.append(f"release-deploy.yml job {job_name} configure-aws-credentials must have with mapping")
                                continue
                            role = with_config.get("role-to-assume")
                            if not isinstance(role, str) or not role.startswith("${{") or not role.endswith("}}"):
                                errors.append(f"release-deploy.yml job {job_name} role-to-assume must come from repository variables/secrets")
                            region = with_config.get("aws-region")
                            if not isinstance(region, str) or not region.startswith("${{") or not region.endswith("}}"):
                                errors.append(f"release-deploy.yml job {job_name} aws-region must come from repository variables")
                            for forbidden_key in ("aws-access-key-id", "aws-secret-access-key"):
                                if forbidden_key in with_config:
                                    errors.append(f"release-deploy.yml job {job_name} must not use static {forbidden_key}")
                        has_oidc_job = True
                if not has_protected_environment_job:
                    errors.append("release-deploy.yml must contain a job with a protected GitHub environment for manual approval")
                if not has_oidc_job:
                    errors.append("release-deploy.yml must configure AWS via OIDC federation")
                if not has_artifact_job:
                    errors.append("release-deploy.yml must pass gate/deploy evidence via artifact actions")
    return {
        "passed": not errors,
        "errors": errors,
        "workflows": summary,
        "manual_environment_approval_required": True,
        "cloud_actions": "NOT EXECUTED",
    }
