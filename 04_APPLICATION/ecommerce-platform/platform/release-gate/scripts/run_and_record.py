#!/usr/bin/env python3
"""Execute a real command and record its actual result into an evidence bundle.

Used by approved CI/pipeline jobs to produce pipeline_executed evidence. It does
not call any cloud API itself; the command it runs must be an approved pipeline
check. Failure still records a FAIL check and exits non-zero so the release gate
blocks deployment.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from release_gate.gate import load_policy


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def initialize_bundle(
    path: Path,
    *,
    release_id: str,
    git_sha: str,
    image_digest: str,
    environment: str,
) -> dict[str, Any]:
    bundle = {
        "schema_version": 1,
        "reference": "56",
        "evidence_kind": "pipeline_executed",
        "release": {
            "release_id": release_id,
            "git_sha": git_sha,
            "image_digest": image_digest,
            "environment": environment,
            "created_at": utc_now(),
            "zero_cost_claimed": False,
            "feature_parity_claimed": False,
            "cross_cloud_equivalence_claimed": False,
            "end_to_end_quantum_safe_claimed": False,
        },
        "checks": [],
    }
    _write_bundle(path, bundle)
    return bundle


def _write_bundle(path: Path, bundle: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(bundle, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.chmod(temporary, 0o600)
    temporary.replace(path)


def record_command(
    bundle_path: Path,
    *,
    category: str,
    name: str,
    command: str,
    details: dict[str, Any] | None = None,
    evidence_dir: Path | None = None,
    timeout_seconds: float = 1800.0,
) -> tuple[dict[str, Any], int]:
    policy = load_policy()
    if category not in policy.get("mandatory_categories", []):
        raise ValueError(f"unknown mandatory category: {category}")
    if not command.strip():
        raise ValueError("command must be non-empty")
    if bundle_path.is_file():
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    else:
        raise ValueError(f"bundle must be initialized first: {bundle_path}")
    output_dir = evidence_dir if evidence_dir is not None else bundle_path.parent / "evidence"
    output_dir.mkdir(parents=True, exist_ok=True)
    started_at = utc_now()
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        returncode = int(completed.returncode)
        stdout = completed.stdout
        stderr = completed.stderr
    except subprocess.TimeoutExpired as error:
        returncode = 124
        stdout = error.stdout.decode("utf-8", errors="replace") if isinstance(error.stdout, bytes) else (error.stdout or "")
        stderr = (
            (error.stderr.decode("utf-8", errors="replace") if isinstance(error.stderr, bytes) else (error.stderr or ""))
            + f"\nTIMEOUT after {timeout_seconds} seconds"
        )
    elapsed = time.perf_counter() - started
    log_path = output_dir / f"{category}.log"
    log_text = (
        f"category: {category}\n"
        f"name: {name}\n"
        f"command: {command}\n"
        f"started_at: {started_at}\n"
        f"exit_code: {returncode}\n"
        f"duration_seconds: {elapsed:.6f}\n"
        + "--- stdout ---\n"
        + stdout
        + "\n--- stderr ---\n"
        + stderr
        + "\n"
    )
    log_path.write_text(log_text, encoding="utf-8")
    digest = hashlib.sha256(log_text.encode("utf-8")).hexdigest()
    check = {
        "category": category,
        "name": name,
        "status": "PASS" if returncode == 0 else "FAIL",
        "command": command,
        "exit_code": returncode,
        "executed_at": started_at,
        "duration_seconds": round(elapsed, 6),
        "evidence_digest": digest,
        "evidence_log": str(log_path.name),
        "details": details or {},
    }
    checks = bundle.get("checks")
    if not isinstance(checks, list):
        checks = []
    checks = [existing for existing in checks if not (isinstance(existing, dict) and existing.get("category") == category)]
    checks.append(check)
    bundle["checks"] = checks
    _write_bundle(bundle_path, bundle)
    return check, returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Initialize evidence bundle or execute/record a real pipeline check")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--init", action="store_true")
    parser.add_argument("--release-id", default="")
    parser.add_argument("--git-sha", default="")
    parser.add_argument("--image-digest", default="")
    parser.add_argument("--environment", default="aws-dev")
    parser.add_argument("--category", default="")
    parser.add_argument("--name", default="")
    parser.add_argument("--command", default="")
    parser.add_argument("--details", default="", help="JSON object details for the check")
    parser.add_argument("--details-file", default="")
    parser.add_argument("--evidence-dir", default="")
    parser.add_argument("--timeout-seconds", type=float, default=1800.0)
    args = parser.parse_args(argv)
    bundle_path = Path(args.bundle)
    try:
        if args.init:
            if not args.release_id or not args.git_sha or not args.image_digest:
                print("--init requires --release-id --git-sha --image-digest", file=sys.stderr)
                return 2
            bundle = initialize_bundle(
                bundle_path,
                release_id=args.release_id,
                git_sha=args.git_sha,
                image_digest=args.image_digest,
                environment=args.environment,
            )
            print(json.dumps({"initialized": str(bundle_path), "evidence_kind": bundle["evidence_kind"], "release": bundle["release"]}, sort_keys=True))
            return 0
        if not args.category or not args.name or not args.command:
            print("recording requires --category --name --command", file=sys.stderr)
            return 2
        details: dict[str, Any] = {}
        if args.details_file:
            details = json.loads(Path(args.details_file).read_text(encoding="utf-8"))
        if args.details:
            details = json.loads(args.details)
        check, returncode = record_command(
            bundle_path,
            category=args.category,
            name=args.name,
            command=args.command,
            details=details,
            evidence_dir=Path(args.evidence_dir) if args.evidence_dir else None,
            timeout_seconds=args.timeout_seconds,
        )
        print(json.dumps(check, sort_keys=True))
        return 0 if returncode == 0 else 1
    except Exception as error:
        print(f"run_and_record failed: {type(error).__name__}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
