#!/usr/bin/env python3
"""Immutable-digest ECS deployment/rollback helper for approved reference 56 runs.

Default mode is an offline plan: verifies release promotion evidence and prints
the target services/digest without calling AWS. `--apply` is approval-gated:
it requires RELEASE_APPROVED=1, validates caller identity against the expected
account, registers task definitions with images pinned as repo@sha256:<digest>,
updates ECS services with circuit-breaker rollback, waits for stability and
writes rollback/deployment evidence. Failure triggers rollback to previous task
definitions. Local validation tests this with a fake aws executable only; real
cloud deployment/rollback is NOT EXECUTED by local validation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from release_gate.promotion import verify_promotion

ACCOUNT_RE = re.compile(r"^[0-9]{12}$")
REGION_RE = re.compile(r"^[a-z]{2}-[a-z]+-[0-9]$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
READ_ONLY_TASK_KEYS = {
    "taskDefinitionArn",
    "revision",
    "status",
    "requiresAttributes",
    "compatibilities",
    "registeredAt",
    "registeredBy",
    "deregisteredAt",
}


class ReleaseDeployError(RuntimeError):
    """Raised when an approved deployment/rollback precondition fails."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ReleaseDeployError(f"expected JSON object: {path}")
    return value


def _deployment_configuration(bundle: dict[str, Any]) -> dict[str, Any]:
    deployment = bundle.get("deployment")
    if not isinstance(deployment, dict):
        raise ReleaseDeployError("bundle.deployment metadata is required for deployment planning")
    account = deployment.get("aws_account_id")
    region = deployment.get("aws_region")
    cluster = deployment.get("cluster")
    registry_prefix = deployment.get("registry_prefix")
    services = deployment.get("services")
    if not isinstance(account, str) or not ACCOUNT_RE.match(account):
        raise ReleaseDeployError("deployment.aws_account_id must be a 12-digit account ID")
    if not isinstance(region, str) or not REGION_RE.match(region):
        raise ReleaseDeployError("deployment.aws_region must be a region name like us-east-1")
    if not isinstance(cluster, str) or not cluster.strip():
        raise ReleaseDeployError("deployment.cluster must be non-empty")
    if not isinstance(registry_prefix, str) or not registry_prefix.strip() or registry_prefix.endswith("/"):
        raise ReleaseDeployError("deployment.registry_prefix must be non-empty without trailing slash")
    if not isinstance(services, list) or not services:
        raise ReleaseDeployError("deployment.services must be a non-empty list")
    normalized: list[dict[str, str]] = []
    seen: set[str] = set()
    for index, service in enumerate(services):
        if not isinstance(service, dict):
            raise ReleaseDeployError(f"deployment.services[{index}] must be an object")
        name = service.get("name")
        container_name = service.get("container_name")
        repository = service.get("image_repository")
        if not all(isinstance(item, str) and item.strip() for item in (name, container_name, repository)):
            raise ReleaseDeployError(
                f"deployment.services[{index}] requires name, container_name and image_repository"
            )
        if name in seen:
            raise ReleaseDeployError(f"duplicate deployment service: {name}")
        seen.add(name)
        normalized.append(
            {"name": name, "container_name": container_name, "image_repository": repository}
        )
    return {
        "aws_account_id": account,
        "aws_region": region,
        "cluster": cluster,
        "registry_prefix": registry_prefix,
        "services": normalized,
        "smoke_urls": [str(url) for url in deployment.get("smoke_urls", []) if isinstance(url, str)],
    }


def _run_aws(aws_bin: str, region: str, arguments: list[str], *, parse_json: bool = True) -> Any:
    command = [aws_bin, *arguments, "--region", region, "--output", "json"]
    completed = subprocess.run(command, text=True, capture_output=True, check=False)
    if completed.returncode != 0:
        raise ReleaseDeployError(
            f"aws command failed ({' '.join(arguments[:2])}): {completed.stderr.strip()[-400:]}"
        )
    if not parse_json:
        return completed.stdout
    output = completed.stdout.strip()
    return json.loads(output) if output else {}


def _verify_caller_identity(aws_bin: str, deployment: dict[str, Any]) -> dict[str, Any]:
    identity = _run_aws(aws_bin, deployment["aws_region"], ["sts", "get-caller-identity"])
    account = identity.get("Account")
    arn = identity.get("Arn", "")
    if account != deployment["aws_account_id"]:
        raise ReleaseDeployError("AWS caller account does not match approved deployment.aws_account_id")
    if not isinstance(arn, str) or ":root" in arn:
        raise ReleaseDeployError("AWS caller must not be the root identity")
    return identity


def _update_service(aws_bin: str, deployment: dict[str, Any], service: str, task_definition: str) -> None:
    _run_aws(
        aws_bin,
        deployment["aws_region"],
        [
            "ecs",
            "update-service",
            "--cluster",
            deployment["cluster"],
            "--service",
            service,
            "--task-definition",
            task_definition,
            "--deployment-configuration",
            "deploymentCircuitBreaker={enable=true,rollback=true},maximumPercent=200,minimumHealthyPercent=100",
        ],
    )


def _wait_stable(aws_bin: str, deployment: dict[str, Any], services: list[str]) -> None:
    _run_aws(
        aws_bin,
        deployment["aws_region"],
        ["ecs", "wait", "services-stable", "--cluster", deployment["cluster"], "--services", *services],
        parse_json=False,
    )


def _register_digest_task_definition(
    aws_bin: str,
    deployment: dict[str, Any],
    service: dict[str, str],
    image_digest: str,
) -> tuple[str, str | None, str]:
    described_services = _run_aws(
        aws_bin,
        deployment["aws_region"],
        ["ecs", "describe-services", "--cluster", deployment["cluster"], "--services", service["name"]],
    )
    service_rows = [row for row in described_services.get("services", []) if row.get("status") != "DELETED"]
    if not service_rows:
        raise ReleaseDeployError(f"ECS service not found: {service['name']}")
    previous_task_definition = service_rows[0].get("taskDefinition")
    if not isinstance(previous_task_definition, str) or not previous_task_definition:
        raise ReleaseDeployError(f"ECS service has no current task definition: {service['name']}")
    described = _run_aws(
        aws_bin,
        deployment["aws_region"],
        ["ecs", "describe-task-definition", "--task-definition", previous_task_definition],
    )
    task_definition = described.get("taskDefinition")
    if not isinstance(task_definition, dict):
        raise ReleaseDeployError(f"unexpected describe-task-definition response for {service['name']}")
    containers = task_definition.get("containerDefinitions")
    if not isinstance(containers, list):
        raise ReleaseDeployError(f"task definition has no containerDefinitions for {service['name']}")
    matching = [container for container in containers if isinstance(container, dict) and container.get("name") == service["container_name"]]
    if len(matching) != 1:
        raise ReleaseDeployError(
            f"expected exactly one container {service['container_name']} in {service['name']} task definition"
        )
    previous_image = str(matching[0].get("image", ""))
    new_task_definition = {
        key: value for key, value in task_definition.items() if key not in READ_ONLY_TASK_KEYS
    }
    new_container_definitions = []
    for container in new_task_definition["containerDefinitions"]:
        if container.get("name") == service["container_name"]:
            new_container = dict(container)
            new_container["image"] = f"{deployment['registry_prefix']}/{service['image_repository']}@{image_digest}"
            new_container_definitions.append(new_container)
        else:
            new_container_definitions.append(container)
    new_task_definition["containerDefinitions"] = new_container_definitions
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as handle:
        json.dump(new_task_definition, handle)
        input_path = handle.name
    try:
        registered = _run_aws(
            aws_bin,
            deployment["aws_region"],
            ["ecs", "register-task-definition", "--cli-input-json", f"file://{input_path}"],
        )
    finally:
        Path(input_path).unlink(missing_ok=True)
    new_arn = registered.get("taskDefinition", {}).get("taskDefinitionArn")
    if not isinstance(new_arn, str) or not new_arn:
        raise ReleaseDeployError(f"register-task-definition did not return an ARN for {service['name']}")
    previous_digest_match = re.search(r"@(sha256:[0-9a-f]{64})$", previous_image)
    previous_digest = previous_digest_match.group(1) if previous_digest_match else None
    return previous_task_definition, previous_digest, new_arn


def _write_evidence(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _rollback_services(aws_bin: str, deployment: dict[str, Any], updates: list[dict[str, Any]]) -> bool:
    success = True
    for update in reversed(updates):
        try:
            _update_service(aws_bin, deployment, update["service"], update["previous_task_definition"])
        except ReleaseDeployError:
            success = False
    try:
        _wait_stable(aws_bin, deployment, [update["service"] for update in updates])
    except ReleaseDeployError:
        success = False
    return success


def apply_release(
    bundle_path: Path,
    report_path: Path,
    *,
    expected_sha: str,
    expected_digest: str,
    expected_environment: str,
    evidence_dir: Path,
    aws_bin: str,
) -> dict[str, Any]:
    passed, summary, errors = verify_promotion(
        bundle_path,
        report_path,
        expected_sha=expected_sha,
        expected_digest=expected_digest,
        expected_environment=expected_environment,
    )
    if not passed:
        raise ReleaseDeployError("promotion verification failed: " + "; ".join(errors))
    if os.environ.get("RELEASE_APPROVED") != "1":
        raise ReleaseDeployError("RELEASE_APPROVED=1 is required for --apply (defence in depth on protected environment)")
    bundle = _load_json(bundle_path)
    deployment = _deployment_configuration(bundle)
    if deployment["aws_account_id"] == "000000000000":
        raise ReleaseDeployError("deployment.aws_account_id must be an approved real 12-digit account ID, not zero example")
    identity = _verify_caller_identity(aws_bin, deployment)
    updates: list[dict[str, Any]] = []
    try:
        for service in deployment["services"]:
            previous_task, previous_digest, new_task = _register_digest_task_definition(
                aws_bin, deployment, service, expected_digest
            )
            updates.append(
                {
                    "service": service["name"],
                    "container_name": service["container_name"],
                    "previous_task_definition": previous_task,
                    "previous_image_digest": previous_digest,
                    "new_task_definition": new_task,
                }
            )
        for update in updates:
            _update_service(aws_bin, deployment, update["service"], update["new_task_definition"])
        _wait_stable(aws_bin, deployment, [item["service"] for item in updates])
        evidence = {
            "reference": "56",
            "applied": True,
            "applied_at": utc_now(),
            "environment": expected_environment,
            "git_sha": expected_sha,
            "image_digest": expected_digest,
            "caller_identity_arn": identity.get("Arn"),
            "aws_region": deployment["aws_region"],
            "cluster": deployment["cluster"],
            "services": updates,
            "rollback_available": True,
            "bundle_digest": summary["bundle_digest"],
        }
        _write_evidence(evidence_dir / "deployment-evidence.json", evidence)
        return evidence
    except Exception as error:
        rollback_success = _rollback_services(aws_bin, deployment, updates) if updates else False
        rollback_evidence = {
            "reference": "56",
            "rollback_triggered": True,
            "trigger_error": f"{type(error).__name__}: {error}",
            "rollback_verified": rollback_success,
            "rolled_back_at": utc_now(),
            "environment": expected_environment,
            "git_sha": expected_sha,
            "image_digest": expected_digest,
            "previous_task_definitions": [
                {
                    "service": item["service"],
                    "previous_task_definition": item["previous_task_definition"],
                    "previous_image_digest": item["previous_image_digest"],
                }
                for item in updates
            ],
            "cloud_actions": "EXECUTED_BY_APPROVED_DEPLOY_SCRIPT",
        }
        _write_evidence(evidence_dir / "rollback-evidence.json", rollback_evidence)
        raise ReleaseDeployError(
            f"deployment failed and rollback_verified={rollback_success}: {error}"
        ) from error


def manual_rollback(
    deployment_evidence_path: Path,
    *,
    evidence_dir: Path,
    aws_bin: str,
) -> dict[str, Any]:
    evidence = _load_json(deployment_evidence_path)
    if evidence.get("applied") is not True:
        raise ReleaseDeployError("deployment evidence does not describe an applied release")
    if os.environ.get("RELEASE_ROLLBACK_APPROVED") != "1":
        raise ReleaseDeployError("RELEASE_ROLLBACK_APPROVED=1 is required for manual rollback")
    updates = evidence.get("services", [])
    if not isinstance(updates, list) or not updates:
        raise ReleaseDeployError("deployment evidence has no service updates to roll back")
    deployment = {
        "aws_region": str(evidence.get("aws_region", "")),
        "cluster": str(evidence.get("cluster", "")),
    }
    if not deployment["aws_region"] or not deployment["cluster"]:
        raise ReleaseDeployError("deployment evidence missing aws_region or cluster")
    rollback_success = _rollback_services(aws_bin, deployment, updates)
    rollback_evidence = {
        "reference": "56",
        "manual_rollback": True,
        "rollback_verified": rollback_success,
        "rolled_back_at": utc_now(),
        "cluster": deployment["cluster"],
        "git_sha": evidence.get("git_sha"),
        "image_digest": evidence.get("image_digest"),
        "previous_task_definitions": [
            {
                "service": item.get("service"),
                "previous_task_definition": item.get("previous_task_definition"),
                "previous_image_digest": item.get("previous_image_digest"),
            }
            for item in updates
            if isinstance(item, dict)
        ],
        "cloud_actions": "EXECUTED_BY_APPROVED_ROLLBACK_SCRIPT",
    }
    _write_evidence(evidence_dir / "rollback-evidence.json", rollback_evidence)
    if not rollback_success:
        raise ReleaseDeployError("manual rollback did not reach stable state")
    return rollback_evidence


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Immutable-digest ECS release deployment/rollback helper")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--expected-sha", required=True)
    parser.add_argument("--expected-digest", required=True)
    parser.add_argument("--expected-environment", default="aws-dev")
    parser.add_argument("--evidence-dir", default="release-evidence")
    parser.add_argument("--aws-bin", default="aws")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--rollback", action="store_true")
    parser.add_argument("--deployment-evidence", default="")
    args = parser.parse_args(argv)
    evidence_dir = Path(args.evidence_dir)
    try:
        if args.apply and args.rollback:
            raise ReleaseDeployError("choose either --apply or --rollback, not both")
        if args.rollback:
            if not args.deployment_evidence:
                raise ReleaseDeployError("--rollback requires --deployment-evidence")
            evidence = manual_rollback(
                Path(args.deployment_evidence), evidence_dir=evidence_dir, aws_bin=args.aws_bin
            )
            print(json.dumps(evidence, indent=2, sort_keys=True))
            return 0
        passed, summary, errors = verify_promotion(
            Path(args.bundle),
            Path(args.report),
            expected_sha=args.expected_sha,
            expected_digest=args.expected_digest,
            expected_environment=args.expected_environment,
        )
        if not passed:
            raise ReleaseDeployError("promotion verification failed: " + "; ".join(errors))
        bundle = _load_json(Path(args.bundle))
        deployment = _deployment_configuration(bundle)
        plan = {
            "reference": "56",
            "mode": "apply" if args.apply else "plan",
            "cloud_actions": "NOT_EXECUTED_BY_PLAN" if not args.apply else "REQUESTED_BY_APPROVED_APPLY",
            "release": summary.get("release"),
            "deployment": deployment,
            "bundle_digest": summary["bundle_digest"],
        }
        if not args.apply:
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        evidence = apply_release(
            Path(args.bundle),
            Path(args.report),
            expected_sha=args.expected_sha,
            expected_digest=args.expected_digest,
            expected_environment=args.expected_environment,
            evidence_dir=evidence_dir,
            aws_bin=args.aws_bin,
        )
        print(json.dumps(evidence, indent=2, sort_keys=True))
        return 0
    except Exception as error:
        print(f"deploy_release failed: {type(error).__name__}: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
