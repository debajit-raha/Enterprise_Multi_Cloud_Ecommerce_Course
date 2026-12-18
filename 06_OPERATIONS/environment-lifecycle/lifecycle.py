#!/usr/bin/env python3
"""Environment lifecycle controller for local-demo and guarded disposable AWS.

Commands: check, plan, up, status, logs, test, down, residual-check.

Safety model:
- local-demo runs only a loopback synthetic HTTP probe (no cloud calls);
- cloud commands fail closed behind ALLOW_CLOUD_READ / ALLOW_CLOUD_LIFECYCLE,
  an approved 12-digit account ID, AWS CLI v2 profile, valid expiry and a
  reviewed Terraform plan before any mutation;
- production/shared/unknown environments and profiles are refused;
- source, IaC, evidence and the remote Terraform state backend are preserved;
- residual-check reports leftovers with owner, billing impact and manual action
  and never claims zero cost.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

VERSION = "1.0.0"
PROJECT_ROOT = Path(__file__).resolve().parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[1]
POLICY_PATH = PROJECT_ROOT / "lifecycle_policy.json"
PROBE_SCRIPT = PROJECT_ROOT / "probe_server.py"
STATE_ROOT_ENV = "ECOMMERCE_LIFECYCLE_STATE_ROOT"
DATE_PATTERN = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
ACCOUNT_PATTERN = re.compile(r"^[0-9]{12}$")
NAME_PATTERN = re.compile(r"^[a-z][a-z0-9-]{0,31}$")

ALLOWED_AWS_VERBS = {
    ("resourcegroupstaggingapi", "get-resources"),
    ("ecs", "list-clusters"),
    ("elbv2", "describe-load-balancers"),
    ("ec2", "describe-nat-gateways"),
    ("ec2", "describe-addresses"),
    ("rds", "describe-db-instances"),
    ("rds", "describe-db-snapshots"),
    ("rds", "describe-db-instance-automated-backups"),
    ("dynamodb", "list-tables"),
    ("dynamodb", "list-backups"),
    ("s3api", "list-buckets"),
    ("ecr", "describe-repositories"),
    ("logs", "describe-log-groups"),
    ("cloudwatch", "describe-alarms"),
    ("cloudwatch", "list-dashboards"),
    ("budgets", "describe-budgets"),
    ("kms", "list-aliases"),
    ("kms", "list-keys"),
    ("secretsmanager", "list-secrets"),
    ("route53", "list-hosted-zones"),
    ("acm", "list-certificates"),
    ("apigateway", "get-rest-apis"),
    ("apigatewayv2", "get-apis"),
    ("apigatewayv2", "get-vpc-links"),
    ("ec2", "describe-network-interfaces"),
    ("ec2", "describe-security-groups"),
    ("ec2", "describe-vpc-endpoints"),
    ("ec2", "describe-vpcs"),
    ("kinesisanalyticsv2", "list-applications"),
    ("ec2", "describe-instances"),
}

REQUIRED_RESIDUAL_IDS = {
    "ecs", "load-balancers", "nat-eips", "rds-aurora", "dynamodb", "s3",
    "ecr", "cloudwatch-budgets", "kms", "secrets-manager", "dns-acm",
    "api-gateway", "network-interfaces", "confluent-cloud", "flink-analytics",
    "hashicorp-runtime-labs", "ci-caches", "saas-trials",
}


class LifecycleError(Exception):
    """Base error with a process exit code."""

    exit_code = 1


class UsageError(LifecycleError):
    exit_code = 2


class RefusalError(LifecycleError):
    exit_code = 3


class GuardError(LifecycleError):
    exit_code = 4


class ExecutionError(LifecycleError):
    exit_code = 5


class ConfirmationError(LifecycleError):
    exit_code = 6


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def write_json_atomic(path: Path, payload: dict[str, Any], mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temp.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.chmod(temp, mode)
    os.replace(temp, path)


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def tail_file(path: Path, lines: int = 20) -> str:
    try:
        content = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    return "\n".join(content[-max(0, lines):])


def validate_policy(policy: dict[str, Any]) -> None:
    if policy.get("schema_version") != 1:
        raise RefusalError("lifecycle_policy.json schema_version must be 1")
    for key in ("allowed_environments", "refused_environment_names",
                "refused_name_fragments", "persistence_profiles", "local",
                "cloud", "protected_paths", "local_residual",
                "residual_categories"):
        if key not in policy:
            raise RefusalError(f"lifecycle_policy.json missing key: {key}")
    for name, env in policy["allowed_environments"].items():
        if env.get("target") not in {"local", "cloud"}:
            raise RefusalError(f"environment {name} has unsupported target")
        for key in ("workspace", "state_key", "ledger_key", "default_profile", "tags"):
            if not env.get(key):
                raise RefusalError(f"environment {name} missing {key}")
        for key_name in ("state_key", "ledger_key"):
            raw = env[key_name]
            pure = Path(raw)
            if pure.is_absolute() or ".." in pure.parts or not raw.strip():
                raise RefusalError(f"environment {name} has unsafe {key_name}")
    for profile_name, profile in policy["persistence_profiles"].items():
        if "allowed" not in profile:
            raise RefusalError(f"persistence profile {profile_name} missing allowed")
    seen: set[str] = set()
    for category in policy["residual_categories"]:
        for key in ("id", "title", "owner", "billing", "manual_action", "commands"):
            if key not in category:
                raise RefusalError(f"residual category missing {key}: {category}")
        if category["id"] in seen:
            raise RefusalError(f"duplicate residual category id: {category['id']}")
        seen.add(category["id"])
        if not isinstance(category["commands"], list):
            raise RefusalError(f"residual category {category['id']} commands must be a list")
    missing = REQUIRED_RESIDUAL_IDS - seen
    if missing:
        raise RefusalError(f"policy missing residual categories: {sorted(missing)}")


def load_policy() -> dict[str, Any]:
    try:
        policy = read_json(POLICY_PATH)
    except (OSError, json.JSONDecodeError) as error:
        raise RefusalError(f"cannot read lifecycle policy: {error}") from error
    if not isinstance(policy, dict):
        raise RefusalError("lifecycle policy must be a JSON object")
    validate_policy(policy)
    return policy


def resolve_state_root(override: str | None, policy: dict[str, Any]) -> Path:
    raw = override or os.environ.get(STATE_ROOT_ENV) or str(PROJECT_ROOT / ".lifecycle")
    state_root = Path(raw).expanduser().resolve()
    if state_root == Path(state_root.anchor) or state_root == Path.home().resolve():
        raise RefusalError(f"refusing unsafe lifecycle state root: {state_root}")
    protected = [(WORKSPACE_ROOT / rel).resolve() for rel in policy["protected_paths"]]
    default_root = (PROJECT_ROOT / ".lifecycle").resolve()
    for path in protected:
        if state_root == path or state_root in path.parents:
            raise RefusalError(
                f"state root {state_root} must not be a protected source/IaC path (overlaps {path})"
            )
        if state_root in path.parents or path in state_root.parents:
            # The only allowed state location inside a protected project tree is the ignored .lifecycle/ directory.
            if default_root in state_root.parents or state_root == default_root:
                continue
            raise RefusalError(
                f"state root {state_root} overlaps protected source/IaC path {path}; use a temp dir or {default_root}"
            )
    if state_root == WORKSPACE_ROOT.resolve():
        raise RefusalError("state root must not be the workspace root")
    return state_root


def safe_state_path(state_root: Path, relative_key: str) -> Path:
    pure = Path(relative_key)
    if pure.is_absolute() or ".." in pure.parts or not relative_key.strip():
        raise RefusalError(f"unsafe lifecycle state key: {relative_key}")
    resolved = (state_root / pure).resolve()
    root = state_root.resolve()
    if resolved != root and root not in resolved.parents:
        raise RefusalError(f"state key escapes state root: {relative_key}")
    return resolved


def remove_tree_safe(path: Path, state_root: Path) -> None:
    if not path.exists() and not path.is_symlink():
        return
    if path.is_symlink():
        path.unlink()
        return
    resolved = path.resolve()
    root = state_root.resolve()
    if root not in resolved.parents:
        raise RefusalError(f"refusing to delete path outside state root: {resolved}")
    shutil.rmtree(resolved)


def nearest_writable(path: Path) -> bool:
    probe = path
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    return probe.exists() and probe.is_dir() and os.access(probe, os.W_OK)


@dataclass
class EnvContext:
    policy: dict[str, Any]
    name: str
    cfg: dict[str, Any]
    target: str
    workspace: str
    region: str
    persistence: str
    profile_cfg: dict[str, Any]
    tags: dict[str, str]
    aws_profile: str | None
    state_key: str
    ledger_key: str
    state_root: Path
    env_root: Path
    state_file: Path
    runtime_dir: Path
    logs_dir: Path
    data_dir: Path
    log_file: Path
    evidence_dir: Path
    retained_dir: Path
    plans_dir: Path
    terraform_dir: Path | None
    backend_hcl: Path | None
    backend_example: Path | None
    protected_paths: list[Path]

    @property
    def is_cloud(self) -> bool:
        return self.target == "cloud"


def resolve_environment_name(policy: dict[str, Any], raw_name: str) -> str:
    name = raw_name.strip()
    if not name or not NAME_PATTERN.match(name):
        raise RefusalError(f"invalid environment name: {raw_name!r}")
    if name in policy["refused_environment_names"]:
        raise RefusalError(f"environment {name!r} is explicitly refused")
    for fragment in policy["refused_name_fragments"]:
        if fragment in name:
            raise RefusalError(f"environment {name!r} contains refused fragment {fragment!r}")
    if name not in policy["allowed_environments"]:
        raise RefusalError(f"unknown environment {name!r}; allowed: {sorted(policy['allowed_environments'])}")
    return name


def validate_iso_date(raw: str) -> date:
    if not DATE_PATTERN.match(raw):
        raise UsageError(f"expiry must be YYYY-MM-DD: {raw!r}")
    try:
        return date.fromisoformat(raw)
    except ValueError as error:
        raise UsageError(f"invalid expiry date {raw!r}: {error}") from error


def build_context(policy: dict[str, Any], state_root: Path, args: argparse.Namespace) -> EnvContext:
    name = resolve_environment_name(policy, args.environment)
    cfg = policy["allowed_environments"][name]
    persistence = getattr(args, "persistence", None) or cfg["default_profile"]
    profile_cfg = policy["persistence_profiles"].get(persistence)
    if not profile_cfg or not profile_cfg.get("allowed"):
        raise RefusalError(f"persistence profile {persistence!r} is not allowed")
    if cfg["target"] == "cloud" and persistence not in policy["cloud"]["allowed_profiles"]:
        raise RefusalError(f"cloud environment {name} allows only: {policy['cloud']['allowed_profiles']}")

    if cfg["target"] == "cloud":
        region = getattr(args, "region", None) or os.environ.get("AWS_REGION") or policy["cloud"]["default_region"]
        if not re.match(r"^[a-z]{2}(-[a-z]+)+-[0-9]$", region):
            raise UsageError(f"invalid AWS region: {region!r}")
    else:
        region = "local"
    aws_profile = None
    if cfg["target"] == "cloud":
        raw_profile = getattr(args, "aws_profile", None) or os.environ.get("AWS_PROFILE")
        aws_profile = raw_profile.strip() if raw_profile else None

    tags = {str(k): str(v) for k, v in cfg["tags"].items()}
    if cfg["target"] == "cloud":
        supplied_expiry = getattr(args, "expiry", None) or os.environ.get(
            policy["cloud"]["expiry_environment_variable"]
        )
        if supplied_expiry:
            validate_iso_date(supplied_expiry)
            tags["expiry"] = supplied_expiry

    state_key = cfg["state_key"]
    ledger_key = cfg["ledger_key"]
    state_file = safe_state_path(state_root, ledger_key)
    env_root = state_file.parent
    runtime_dir = env_root / "runtime"
    logs_dir = runtime_dir / "logs"
    data_dir = runtime_dir / "data"
    terraform_dir = backend_hcl = backend_example = None
    if cfg["target"] == "cloud":
        if "terraform_dir" not in cfg:
            raise RefusalError(f"cloud environment {name} missing terraform_dir")
        terraform_dir = (WORKSPACE_ROOT / cfg["terraform_dir"]).resolve()
        backend_hcl = terraform_dir / cfg.get("backend_config", "backend.hcl")
        backend_example = terraform_dir / cfg.get("backend_example", "backend.hcl.example")

    return EnvContext(
        policy=policy,
        name=name,
        cfg=cfg,
        target=cfg["target"],
        workspace=cfg["workspace"],
        region=region,
        persistence=persistence,
        profile_cfg=profile_cfg,
        tags=tags,
        aws_profile=aws_profile,
        state_key=state_key,
        ledger_key=ledger_key,
        state_root=state_root,
        env_root=env_root,
        state_file=state_file,
        runtime_dir=runtime_dir,
        logs_dir=logs_dir,
        data_dir=data_dir,
        log_file=logs_dir / "probe.log",
        evidence_dir=env_root / "evidence",
        retained_dir=env_root / "retained-data",
        plans_dir=env_root / "plans",
        terraform_dir=terraform_dir,
        backend_hcl=backend_hcl,
        backend_example=backend_example,
        protected_paths=[(WORKSPACE_ROOT / rel).resolve() for rel in policy["protected_paths"]],
    )


def print_environment(ctx: EnvContext, expected_account: str | None = None,
                      verified_account: str | None = None) -> None:
    print(f"Environment: {ctx.name} (target={ctx.target}, workspace={ctx.workspace}, region={ctx.region})")
    print(f"Project: {ctx.policy.get('project', 'environment-lifecycle')} (region={ctx.region}, workspace={ctx.workspace})")
    print(f"Persistence profile: {ctx.persistence} — {ctx.profile_cfg.get('description', '')}")
    print(f"State key (display/remote): {ctx.state_key}")
    print(f"Local lifecycle ledger: {ctx.state_file}")
    print(f"Tags: {', '.join(f'{k}={v}' for k, v in sorted(ctx.tags.items()))}")
    if ctx.is_cloud:
        print(f"Account/tenant: expected guard={expected_account or '<missing>'}; verified={verified_account or '<not verified>'}")
        print(f"AWS profile guard: {ctx.aws_profile or '<missing AWS_PROFILE/--aws-profile>'}")
        print(f"Terraform directory: {ctx.terraform_dir}")
        print(f"Backend config (ignored by git): {ctx.backend_hcl}")
    else:
        print("Account/tenant: local only — no cloud account, credentials or billing")
    print("Cost note: no command claims zero provider cost; cloud billing can lag.")


def require_typed_confirmation(ctx: EnvContext, provided: str | None, action: str) -> None:
    token = provided
    if token is None:
        if sys.stdin.isatty():
            try:
                token = input(f"Type the environment name '{ctx.name}' to confirm {action}: ").strip()
            except EOFError as error:
                raise ConfirmationError(f"{action} cancelled: no confirmation input") from error
        else:
            raise ConfirmationError(
                f"{action} requires typed confirmation: pass --confirm {ctx.name} or run interactively"
            )
    if token != ctx.name:
        raise ConfirmationError(f"{action} refused: typed confirmation did not match '{ctx.name}'")


# ---------------------------------------------------------------------------
# Shared HTTP, evidence and local process helpers
# ---------------------------------------------------------------------------

_HTTP_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def http_get(url: str, timeout: float = 5.0) -> dict[str, Any]:
    request = urllib.request.Request(
        url, headers={"Accept": "application/json", "User-Agent": f"env-lifecycle/{VERSION}"}, method="GET"
    )
    try:
        with _HTTP_OPENER.open(request, timeout=timeout) as response:
            status = response.status
            raw = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as error:
        status = error.code
        raw = error.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        return {"ok": False, "status": None, "json": None, "text": "", "error": str(error)}
    parsed = None
    try:
        parsed = json.loads(raw) if raw.strip() else None
    except json.JSONDecodeError:
        parsed = None
    return {
        "ok": 200 <= status < 300,
        "status": status,
        "json": parsed,
        "text": raw[:600],
        "error": None,
    }


def save_evidence(ctx: EnvContext, prefix: str, payload: dict[str, Any]) -> Path:
    ctx.evidence_dir.mkdir(parents=True, exist_ok=True)
    path = ctx.evidence_dir / f"{prefix}-{utc_stamp()}.json"
    record = {
        "schema_version": 1,
        "tool_version": VERSION,
        "generated_at": utc_now(),
        "environment": ctx.name,
        "target": ctx.target,
        "workspace": ctx.workspace,
        "region": ctx.region,
        "persistence_profile": ctx.persistence,
        "tags": ctx.tags,
        "zero_cost_claimed": False,
    }
    record.update(payload)
    write_json_atomic(path, record)
    return path


def read_local_state(ctx: EnvContext) -> dict[str, Any] | None:
    if not ctx.state_file.is_file():
        return None
    try:
        state = read_json(ctx.state_file)
    except (OSError, json.JSONDecodeError) as error:
        raise ExecutionError(f"state file unreadable or corrupt: {ctx.state_file}: {error}") from error
    if not isinstance(state, dict):
        raise ExecutionError(f"state file is not a JSON object: {ctx.state_file}")
    return state


def port_open(host: str, port: int, timeout: float = 0.3) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def process_command_line(pid: int) -> str | None:
    try:
        if os.name == "nt":
            command = [
                "powershell", "-NoProfile", "-Command",
                f"(Get-CimInstance Win32_Process -Filter \"ProcessId={pid}\").CommandLine",
            ]
        else:
            command = ["ps", "-p", str(pid), "-o", "command="]
        completed = subprocess.run(command, capture_output=True, text=True, timeout=8, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if completed.returncode != 0:
        return None
    return completed.stdout.strip()


def probe_is_owned(state: dict[str, Any] | None) -> bool:
    if not state:
        return False
    try:
        pid = int(state.get("pid", 0))
    except (TypeError, ValueError):
        return False
    if not pid_alive(pid):
        return False
    command = process_command_line(pid)
    token = str(state.get("instance_token", ""))
    if not command or not token:
        return False
    return "probe_server.py" in command and "--instance-token" in command and token in command


def print_checks(title: str, items: list[dict[str, Any]]) -> None:
    print(title)
    for item in items:
        if item.get("passed") is None:
            label = "SKIP"
        elif item.get("passed"):
            label = "PASS"
        else:
            label = "FAIL"
        print(f"  [{label}] {item['name']}: {item.get('detail', '')}")


def checks_ok(items: list[dict[str, Any]]) -> bool:
    return all(item.get("passed") is not False for item in items)


def local_check_items(ctx: EnvContext) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    py_ok = sys.version_info >= (3, 10)
    items.append({
        "name": "python",
        "passed": py_ok,
        "detail": f"Python {sys.version.split()[0]} (need >= 3.10)",
    })
    items.append({
        "name": "probe-script",
        "passed": PROBE_SCRIPT.is_file(),
        "detail": str(PROBE_SCRIPT),
    })
    writable = nearest_writable(ctx.state_root)
    items.append({
        "name": "state-root-writable",
        "passed": writable,
        "detail": f"{ctx.state_root} (nearest existing parent writable={writable})",
    })
    # Read-only daemon/port check: never start or modify anything here.
    state = None
    state_error = ""
    try:
        state = read_local_state(ctx)
    except ExecutionError as error:
        state_error = str(error)
    items.append({
        "name": "state-ledger",
        "passed": not state_error,
        "detail": state_error or (f"present, status={state.get('status')}" if state else "not created yet"),
    })
    host = ctx.policy["local"]["host"]
    port = int(state.get("port")) if state and state.get("port") else int(ctx.policy["local"]["default_port"])
    if state and state.get("status") == "running":
        owned = probe_is_owned(state)
        items.append({
            "name": "local-probe",
            "passed": owned,
            "detail": f"state pid={state.get('pid')} owned={owned}; use env status/logs",
        })
        response = http_get(f"http://{host}:{port}/health/ready", timeout=2.0)
        items.append({
            "name": "local-probe-health",
            "passed": response["status"] == 200,
            "detail": f"GET http://{host}:{port}/health/ready -> {response['status']}",
        })
    else:
        occupied = port_open(host, port)
        items.append({
            "name": "local-port",
            "passed": not occupied,
            "detail": f"{host}:{port} {'occupied by unknown process' if occupied else 'free'}",
        })
    items.append({
        "name": "cloud-boundary",
        "passed": True,
        "detail": "local target uses loopback only; no AWS credentials/account/API touched",
    })
    return items


def local_plan_lines(ctx: EnvContext, state: dict[str, Any] | None, port: int) -> list[str]:
    lines = [f"Plan for {ctx.name} (local-demo, profile={ctx.persistence}):"]
    if probe_is_owned(state):
        lines.append(f"  - Probe already running: pid={state.get('pid')}, http://{ctx.policy['local']['host']}:{state.get('port')}")
        lines.append("  - Up will verify health/smoke, run smoke tests and add evidence (no duplicate process).")
    elif state and state.get("status") == "running":
        lines.append("  - State says running, but the recorded process is not verified as this probe (will not kill it).")
        lines.append("  - Start is blocked until the stale state/port is reviewed.")
    else:
        lines.append(f"  - Start 1 loopback-only synthetic probe on {ctx.policy['local']['host']}:{port}")
        lines.append(f"  - Create runtime log and synthetic marker under {ctx.runtime_dir}")
    lines.append("  - Preserve source, IaC, lifecycle policy and existing evidence files.")
    if ctx.persistence == "retain-demo-data":
        lines.append("  - Down will preserve synthetic data under retained-data/ (local disk only).")
    else:
        lines.append("  - Down will delete disposable runtime data for ephemeral-demo.")
    lines.append("  - Run HTTP smoke tests (/health/live, /health/ready, /api/info, /api/synthetic, 404 negative).")
    lines.append("  - Save JSON evidence under evidence/.")
    lines.append("Cost: USD 0 and no cloud resource; loopback process and local disk only.")
    return lines


def smoke_local(ctx: EnvContext, state: dict[str, Any]) -> list[dict[str, Any]]:
    host = str(state.get("host") or ctx.policy["local"]["host"])
    port = int(state["port"])
    base = f"http://{host}:{port}"
    results: list[dict[str, Any]] = []

    live = http_get(f"{base}/health/live", timeout=3.0)
    live_json = live.get("json") or {}
    results.append({
        "name": "health-live",
        "url": f"{base}/health/live",
        "status": live["status"],
        "passed": live["status"] == 200 and live_json.get("status") == "UP"
        and live_json.get("environment") == ctx.name and live_json.get("profile") == ctx.persistence,
        "detail": json.dumps(live_json, sort_keys=True) if live_json else str(live.get("error")),
    })

    ready = http_get(f"{base}/health/ready", timeout=3.0)
    ready_json = ready.get("json") or {}
    results.append({
        "name": "health-ready",
        "url": f"{base}/health/ready",
        "status": ready["status"],
        "passed": ready["status"] == 200 and ready_json.get("status") == "READY",
        "detail": json.dumps(ready_json, sort_keys=True) if ready_json else str(ready.get("error")),
    })

    info = http_get(f"{base}/api/info", timeout=3.0)
    info_json = info.get("json") or {}
    results.append({
        "name": "api-info",
        "url": f"{base}/api/info",
        "status": info["status"],
        "passed": info["status"] == 200 and info_json.get("environment") == ctx.name
        and info_json.get("profile") == ctx.persistence and info_json.get("synthetic_only") is True
        and info_json.get("pid") == state.get("pid"),
        "detail": "synthetic_only=true, environment/profile/pid match state"
        if info_json else str(info.get("error")),
    })

    synthetic = http_get(f"{base}/api/synthetic", timeout=3.0)
    synthetic_json = ((synthetic.get("json") or {}).get("data") or {})
    results.append({
        "name": "synthetic-data",
        "url": f"{base}/api/synthetic",
        "status": synthetic["status"],
        "passed": synthetic["status"] == 200 and synthetic_json.get("synthetic") is True
        and synthetic_json.get("environment") == ctx.name,
        "detail": "local synthetic marker readable",
    })

    missing = http_get(f"{base}/api/not-found", timeout=3.0)
    results.append({
        "name": "negative-404",
        "url": f"{base}/api/not-found",
        "status": missing["status"],
        "passed": missing["status"] == 404,
        "detail": "unknown path rejected with JSON 404",
    })
    return results


def terminate_child_process(proc: subprocess.Popen[Any]) -> None:
    if proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass


def start_local_probe(ctx: EnvContext, port: int) -> dict[str, Any]:
    host = ctx.policy["local"]["host"]
    if port < 1 or port > 65535:
        raise UsageError(f"invalid port: {port}")
    if port_open(host, port):
        raise ExecutionError(f"cannot start probe: {host}:{port} is already in use")
    ctx.logs_dir.mkdir(parents=True, exist_ok=True)
    ctx.data_dir.mkdir(parents=True, exist_ok=True)
    token = secrets.token_hex(16)
    command = [
        sys.executable, str(PROBE_SCRIPT), "--host", host, "--port", str(port),
        "--environment", ctx.name, "--profile", ctx.persistence,
        "--instance-token", token, "--data-dir", str(ctx.data_dir),
    ]
    creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) if os.name == "nt" else 0
    with ctx.log_file.open("ab") as log_handle:
        proc = subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,
            stdout=log_handle,
            stderr=subprocess.STDOUT,
            start_new_session=(os.name != "nt"),
            creationflags=creationflags,
        )
    timeout = float(ctx.policy["local"]["startup_timeout_seconds"])
    deadline = time.monotonic() + timeout
    ready = False
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            break
        response = http_get(f"http://{host}:{port}/health/ready", timeout=1.0)
        if response["status"] == 200:
            ready = True
            break
        time.sleep(0.15)
    if not ready:
        terminate_child_process(proc)
        raise ExecutionError(
            f"local probe failed to become ready within {timeout}s; log tail:\n{tail_file(ctx.log_file, 15)}"
        )
    state = {
        "schema_version": 1,
        "environment": ctx.name,
        "target": "local",
        "workspace": ctx.workspace,
        "region": "local",
        "account": "local-only-no-cloud",
        "persistence_profile": ctx.persistence,
        "tags": ctx.tags,
        "state_key": ctx.state_key,
        "status": "running",
        "pid": proc.pid,
        "port": port,
        "host": host,
        "instance_token": token,
        "started_at": utc_now(),
        "stopped_at": None,
        "runtime_dir": str(ctx.runtime_dir),
        "log_file": str(ctx.log_file),
        "data_dir": str(ctx.data_dir),
        "evidence_dir": str(ctx.evidence_dir),
        "tool_version": VERSION,
    }
    write_json_atomic(ctx.state_file, state)
    return state


def stop_local_probe(ctx: EnvContext, state: dict[str, Any] | None) -> dict[str, Any]:
    if not state or not state.get("pid"):
        return {"was_running": False, "detail": "no recorded local process"}
    try:
        pid = int(state["pid"])
    except (TypeError, ValueError):
        return {"was_running": False, "detail": "recorded pid is invalid"}
    if not pid_alive(pid):
        return {"was_running": False, "detail": f"pid {pid} is not running"}
    if not probe_is_owned(state):
        raise ExecutionError(
            f"refusing to signal pid {pid}: command line does not match this environment's probe instance token"
        )
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError as error:
        raise ExecutionError(f"could not send SIGTERM to pid {pid}: {error}") from error
    deadline = time.monotonic() + 5.0
    while time.monotonic() < deadline and pid_alive(pid):
        time.sleep(0.1)
    forced = False
    if pid_alive(pid):
        forced = True
        try:
            os.kill(pid, getattr(signal, "SIGKILL", signal.SIGTERM))
        except OSError as error:
            raise ExecutionError(f"could not force-stop pid {pid}: {error}") from error
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline and pid_alive(pid):
            time.sleep(0.1)
    if pid_alive(pid):
        raise ExecutionError(f"probe pid {pid} is still alive after stop attempt")
    return {
        "was_running": True,
        "pid": pid,
        "forced_kill": forced,
        "detail": f"pid {pid} stopped; verified not alive",
    }

# ---------------------------------------------------------------------------
# Local residuals and offline contract checks
# ---------------------------------------------------------------------------

def local_residual_rows(ctx: EnvContext, state: dict[str, Any] | None) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    policy_rows = {row["id"]: row for row in ctx.policy["local_residual"]}

    if state and state.get("pid"):
        pid = int(state["pid"])
        if probe_is_owned(state):
            rows.append({
                "id": "probe-process",
                "title": policy_rows["probe-process"]["title"],
                "owner": policy_rows["probe-process"]["owner"],
                "billing": policy_rows["probe-process"]["billing"],
                "status": "FOUND",
                "expected": True,
                "detail": f"local probe pid={pid} is active (environment is up)",
                "manual_action": policy_rows["probe-process"]["action"],
            })
        elif pid_alive(pid):
            rows.append({
                "id": "probe-process",
                "title": policy_rows["probe-process"]["title"],
                "owner": policy_rows["probe-process"]["owner"],
                "billing": policy_rows["probe-process"]["billing"],
                "status": "UNKNOWN",
                "expected": False,
                "detail": f"pid {pid} is alive but its command line/token is not verified as this probe",
                "manual_action": "Inspect pid manually; do not kill unrelated processes; recreate state after review.",
            })
        else:
            rows.append({
                "id": "probe-process",
                "title": policy_rows["probe-process"]["title"],
                "owner": policy_rows["probe-process"]["owner"],
                "billing": policy_rows["probe-process"]["billing"],
                "status": "CLEAN",
                "expected": True,
                "detail": f"recorded pid {pid} is not running",
                "manual_action": policy_rows["probe-process"]["action"],
            })
    else:
        rows.append({
            "id": "probe-process",
            "title": policy_rows["probe-process"]["title"],
            "owner": policy_rows["probe-process"]["owner"],
            "billing": policy_rows["probe-process"]["billing"],
            "status": "CLEAN",
            "expected": True,
            "detail": "no recorded probe pid",
            "manual_action": policy_rows["probe-process"]["action"],
        })

    runtime_exists = ctx.runtime_dir.exists()
    running_expected = bool(state and state.get("status") == "running" and probe_is_owned(state))
    rows.append({
        "id": "runtime-data",
        "title": policy_rows["runtime-data"]["title"],
        "owner": policy_rows["runtime-data"]["owner"],
        "billing": policy_rows["runtime-data"]["billing"],
        "status": "FOUND" if runtime_exists else "CLEAN",
        "expected": (not runtime_exists) or running_expected,
        "detail": f"runtime directory exists: {ctx.runtime_dir}" if runtime_exists else "runtime directory absent",
        "manual_action": policy_rows["runtime-data"]["action"],
    })

    retained_entries = sorted(ctx.retained_dir.iterdir()) if ctx.retained_dir.is_dir() else []
    rows.append({
        "id": "retained-data",
        "title": policy_rows["retained-data"]["title"],
        "owner": policy_rows["retained-data"]["owner"],
        "billing": policy_rows["retained-data"]["billing"],
        "status": "FOUND" if retained_entries else "CLEAN",
        "expected": ctx.persistence == "retain-demo-data" or not retained_entries,
        "detail": f"{len(retained_entries)} retained snapshot(s) under {ctx.retained_dir}"
        if retained_entries else "no retained snapshots",
        "manual_action": policy_rows["retained-data"]["action"],
    })

    evidence_files = sorted(ctx.evidence_dir.glob("*.json")) if ctx.evidence_dir.is_dir() else []
    rows.append({
        "id": "evidence",
        "title": policy_rows["evidence"]["title"],
        "owner": policy_rows["evidence"]["owner"],
        "billing": policy_rows["evidence"]["billing"],
        "status": "FOUND" if evidence_files else "CLEAN",
        "expected": True,
        "detail": f"{len(evidence_files)} evidence file(s) retained under {ctx.evidence_dir}",
        "manual_action": policy_rows["evidence"]["action"],
    })

    temp_files: list[str] = []
    if ctx.env_root.is_dir():
        for candidate in ctx.env_root.rglob("*"):
            if candidate.is_file() and (
                candidate.name.endswith((".tmp", ".part", ".tfplan"))
                or candidate.name.startswith(".") and candidate.suffix == ".tmp"
            ):
                temp_files.append(str(candidate.relative_to(ctx.env_root)))
    rows.append({
        "id": "temp-files",
        "title": policy_rows["temp-files"]["title"],
        "owner": policy_rows["temp-files"]["owner"],
        "billing": policy_rows["temp-files"]["billing"],
        "status": "FOUND" if temp_files else "CLEAN",
        "expected": not temp_files,
        "detail": f"leftover temp/plan files: {', '.join(temp_files[:10])}" if temp_files else "none",
        "manual_action": policy_rows["temp-files"]["action"],
    })

    if state is None:
        rows.append({
            "id": "state-ledger",
            "title": "Local lifecycle state ledger",
            "owner": "course learner",
            "billing": "none (local disk)",
            "status": "CLEAN",
            "expected": True,
            "detail": "not created yet",
            "manual_action": "No action; env up creates it.",
        })
    return rows


def local_residual_report(ctx: EnvContext, state: dict[str, Any] | None) -> dict[str, Any]:
    rows = local_residual_rows(ctx, state)
    return {
        "generated_at": utc_now(),
        "environment": ctx.name,
        "target": "local",
        "cloud_executed": False,
        "rows": rows,
        "summary": summarize_rows(rows),
        "billing_lag_hours": ctx.policy["cloud"]["billing_lag_hours"],
        "settlement_note": ctx.policy["cloud"]["settlement_note"],
        "zero_cost_claimed": False,
        "note": "Local loopback/disk check only. No AWS account, API, cloud resource or provider billing was inspected; local checks cannot prove cloud zero cost.",
    }


def summarize_rows(rows: list[dict[str, Any]]) -> dict[str, int]:
    summary = {"found": 0, "clean": 0, "unknown": 0, "manual_review": 0, "unexpected": 0}
    for row in rows:
        status = str(row.get("status", "")).lower()
        if status in summary:
            summary[status] += 1
        if status in {"found", "unknown"} and not row.get("expected", False):
            summary["unexpected"] += 1
    return summary


def run_local_cleanup(ctx: EnvContext, state: dict[str, Any] | None) -> dict[str, Any]:
    actions: list[dict[str, Any]] = []
    stopped = stop_local_probe(ctx, state)
    actions.append({"action": "stop-probe", **stopped})
    retained_path: str | None = None
    if ctx.runtime_dir.exists():
        if ctx.persistence == "retain-demo-data" and ctx.data_dir.is_dir():
            stamp = utc_stamp()
            dest = ctx.retained_dir / stamp
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(ctx.data_dir), str(dest))
            retained_path = str(dest)
            actions.append({"action": "retain-data", "path": retained_path,
                            "detail": "synthetic local data retained for explicit recreate path"})
        remove_tree_safe(ctx.runtime_dir, ctx.state_root)
        actions.append({"action": "remove-runtime", "path": str(ctx.runtime_dir)})
    return {"actions": actions, "retained_path": retained_path}


def run_contract_checks(ctx: EnvContext) -> list[dict[str, Any]]:
    policy = ctx.policy
    items: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        items.append({"name": name, "passed": passed, "detail": detail})

    add("schema", policy.get("schema_version") == 1, f"schema_version={policy.get('schema_version')}")
    add("allowlist", set(policy["allowed_environments"]) == {"local-demo", "aws-dev"},
        f"allowed={sorted(policy['allowed_environments'])}")
    add("refuse-names", {"prod", "production", "shared", "unknown"} <= set(policy["refused_environment_names"]),
        f"refused names={policy['refused_environment_names']}")
    add("production-profile-disabled", not policy["persistence_profiles"].get("production", {}).get("allowed", False),
        "production persistence profile allowed=false")
    add("cloud-profile-allowlist", policy["cloud"]["allowed_profiles"] == ["ephemeral-demo"],
        f"cloud allowed profiles={policy['cloud']['allowed_profiles']}")
    add("cloud-guards", bool(policy["cloud"].get("guard_environment_variable"))
        and bool(policy["cloud"].get("read_guard_environment_variable")),
        f"write={policy['cloud'].get('guard_environment_variable')}, read={policy['cloud'].get('read_guard_environment_variable')}")
    missing_paths = [str(path) for path in ctx.protected_paths if not path.exists()]
    add("protected-paths-exist", not missing_paths, f"missing={missing_paths}" if missing_paths else f"{len(ctx.protected_paths)} protected paths present")
    terraform_dir = WORKSPACE_ROOT / "05_INFRASTRUCTURE/terraform/environments/aws-dev"
    locals_text = (terraform_dir / "locals.tf").read_text(encoding="utf-8") if (terraform_dir / "locals.tf").is_file() else ""
    add("terraform-tags", all(token in locals_text for token in ("iac-owner", "data-class", "cost-center")),
        "aws-dev locals define iac-owner/data-class/cost-center tags")
    contract_text = (WORKSPACE_ROOT / "06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md").read_text(encoding="utf-8") if (WORKSPACE_ROOT / "06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md").is_file() else ""
    add("lifecycle-contract", "ephemeral-demo" in contract_text and "residual-check" in contract_text,
        "06_OPERATIONS/ENVIRONMENT_LIFECYCLE.md present with persistence/residual contract")
    category_ids = {row["id"] for row in policy["residual_categories"]}
    add("residual-categories", REQUIRED_RESIDUAL_IDS <= category_ids,
        f"categories={len(category_ids)} required={len(REQUIRED_RESIDUAL_IDS)}")
    command_violations: list[str] = []
    command_total = 0
    for category in policy["residual_categories"]:
        for command_text in category["commands"]:
            command_total += 1
            try:
                tokens = shlex.split(command_text)
            except ValueError as error:
                command_violations.append(f"{category['id']}: unparsable command: {error}")
                continue
            reason = forbidden_policy_command(tokens)
            if reason:
                command_violations.append(f"{category['id']}: {reason}")
            if "--output" not in tokens or "--region" not in tokens:
                command_violations.append(f"{category['id']}: command missing --region/--output")
    add("residual-commands-readonly", not command_violations,
        f"{command_total} policy commands allowlisted read-only" if not command_violations
        else "; ".join(command_violations[:5]))
    manual_only = [row["id"] for row in policy["residual_categories"] if not row["commands"]]
    add("manual-review-categories", bool(manual_only),
        f"non-AWS/external categories reported MANUAL_REVIEW: {manual_only}")
    example_text = (terraform_dir / "backend.hcl.example").read_text(encoding="utf-8") if (terraform_dir / "backend.hcl.example").is_file() else ""
    example_key_match = re.search(r'^\s*key\s*=\s*"([^"]+)"', example_text, re.MULTILINE)
    expected_state_key = str(policy["allowed_environments"]["aws-dev"]["state_key"])
    add("backend-example-key", bool(example_key_match and example_key_match.group(1) == expected_state_key),
        f"backend.hcl.example key={example_key_match.group(1) if example_key_match else '<missing>'} expected={expected_state_key}")
    outputs_text = (terraform_dir / "outputs.tf").read_text(encoding="utf-8") if (terraform_dir / "outputs.tf").is_file() else ""
    required_outputs = (
        "edge_enabled", "edge_api_invoke_url", "runtime_cluster_name",
        "runtime_service_count", "observability_alarm_count", "log_group_names",
    )
    missing_outputs = [name for name in required_outputs if f'output "{name}"' not in outputs_text]
    add("terraform-status-smoke-outputs", not missing_outputs,
        "required runtime/edge/observability outputs present" if not missing_outputs
        else f"missing outputs: {missing_outputs}")
    add("billing-lag-disclosed", "lag" in policy["cloud"]["settlement_note"].lower()
        and policy["cloud"]["billing_lag_hours"] > 0,
        f"billing_lag_hours={policy['cloud']['billing_lag_hours']}")
    local_ids = {row["id"] for row in policy["local_residual"]}
    add("local-residual-categories", {"probe-process", "runtime-data", "retained-data", "evidence", "temp-files"} <= local_ids,
        f"local residual ids={sorted(local_ids)}")
    for name in ("production", "shared", "unknown"):
        refused = False
        try:
            resolve_environment_name(policy, name)
        except RefusalError:
            refused = True
        add(f"refuse-{name}", refused, f"environment {name!r} refused={refused}")
    add("task-policy-prod", ctx.name != "production" and ctx.persistence != "production",
        f"selected environment={ctx.name}, persistence={ctx.persistence}")
    return items


def forbidden_policy_command(tokens: list[str]) -> str | None:
    if len(tokens) < 3 or tokens[0] != "aws":
        return "command must start with 'aws <service> <read-verb>'"
    service, verb = tokens[1], tokens[2]
    if (service, verb) not in ALLOWED_AWS_VERBS:
        return f"AWS operation is not allowlisted as read-only: {service} {verb}"
    return None

# ---------------------------------------------------------------------------
# Cloud guardrails, preflight, Terraform and read-only AWS helpers
# ---------------------------------------------------------------------------

def require_cloud_read(ctx: EnvContext, args: argparse.Namespace, write_implies_read: bool = False) -> None:
    cloud = ctx.policy["cloud"]
    allow = bool(getattr(args, "cloud_read", False)) or os.environ.get(cloud["read_guard_environment_variable"]) == "1"
    if write_implies_read and os.environ.get(cloud["guard_environment_variable"]) == "1":
        allow = True
    if not allow:
        raise GuardError(
            "live AWS read blocked before any AWS call: set "
            f"{cloud['read_guard_environment_variable']}=1 (or pass --cloud-read) only after account, region, profile and budget approval"
        )


def require_cloud_write(ctx: EnvContext) -> None:
    guard = ctx.policy["cloud"]["guard_environment_variable"]
    if os.environ.get(guard) != "1":
        raise GuardError(
            f"cloud mutation blocked before any AWS call: set {guard}=1 only after explicit approval of account, region, budget, expiry and reviewed plan"
        )


def run_command(command: list[str], cwd: Path | None = None, env: dict[str, str] | None = None,
                timeout: int = 120, check: bool = True) -> subprocess.CompletedProcess[str]:
    try:
        completed = subprocess.run(
            command, cwd=str(cwd) if cwd else None, env=env, capture_output=True,
            text=True, timeout=timeout, check=False,
        )
    except FileNotFoundError as error:
        raise ExecutionError(f"command not found: {command[0]}") from error
    except subprocess.TimeoutExpired as error:
        raise ExecutionError(f"command timed out after {timeout}s: {command[0]} {command[1] if len(command) > 1 else ''}") from error
    if check and completed.returncode != 0:
        stderr = (completed.stderr or completed.stdout or "").strip()
        raise ExecutionError(
            f"command failed (exit {completed.returncode}): {' '.join(command[:4])}... {stderr[-1200:]}"
        )
    return completed


def tool_version(name: str) -> tuple[str | None, str]:
    path = shutil.which(name)
    if not path:
        return None, "not found on PATH"
    try:
        completed = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=15, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        return path, f"version check failed: {error}"
    text = (completed.stdout or completed.stderr or "").strip().splitlines()
    return path, text[0] if text else f"exit {completed.returncode}"


def parse_backend_hcl(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("//") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        value = value.strip().strip('"')
        values[key.strip()] = value
    return values


def cloud_expected_account(ctx: EnvContext, args: argparse.Namespace) -> str | None:
    value = getattr(args, "expected_account", None) or os.environ.get(
        ctx.policy["cloud"]["expected_account_environment_variable"]
    )
    return value.strip() if value else None


def cloud_aws_profile(args: argparse.Namespace) -> str | None:
    value = getattr(args, "aws_profile", None) or os.environ.get("AWS_PROFILE")
    return value.strip() if value else None


def cloud_expiry(ctx: EnvContext, args: argparse.Namespace) -> str | None:
    value = getattr(args, "expiry", None) or os.environ.get(
        ctx.policy["cloud"]["expiry_environment_variable"]
    ) or ctx.tags.get("expiry")
    if value and "<" not in value and "REPLACE" not in value.upper():
        return value.strip()
    return None


def cloud_check_items(ctx: EnvContext, args: argparse.Namespace, require_future_expiry: bool = True) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    """Run static checks and then (only) the read-only STS caller identity call.

    Callers must enforce require_cloud_read() first. No file is written here.
    """
    items: list[dict[str, Any]] = []
    live: dict[str, Any] | None = None

    def add(name: str, passed: bool, detail: str) -> None:
        items.append({"name": name, "passed": passed, "detail": detail})

    expected_account = cloud_expected_account(ctx, args)
    profile = cloud_aws_profile(args)
    expiry = cloud_expiry(ctx, args)
    add("environment-allowlisted", ctx.name in ctx.policy["allowed_environments"], ctx.name)
    add("cloud-persistence", ctx.persistence in ctx.policy["cloud"]["allowed_profiles"],
        f"profile={ctx.persistence}; allowed={ctx.policy['cloud']['allowed_profiles']}")
    account_ok = bool(expected_account and ACCOUNT_PATTERN.match(expected_account))
    add("expected-account", account_ok,
        f"expected 12-digit account via {ctx.policy['cloud']['expected_account_environment_variable']} or --expected-account: {expected_account or 'missing'}")
    expiry_ok = False
    expiry_detail = "missing expiry"
    if expiry:
        try:
            expiry_date = validate_iso_date(expiry)
            past = expiry_date < date.today()
            expiry_ok = (not past) if require_future_expiry else True
            expiry_detail = f"expiry={expiry}; today={date.today().isoformat()}; past={past}; future_required={require_future_expiry}"
        except UsageError as error:
            expiry_detail = str(error)
    add("expiry-tag", expiry_ok, expiry_detail)

    terraform_path, terraform_version = tool_version("terraform")
    add("terraform-cli", bool(terraform_path), f"{terraform_path or 'missing'} ({terraform_version})")
    aws_path, aws_version = tool_version("aws")
    aws_v2 = bool(aws_path) and (aws_version.startswith("aws-cli/2") or (aws_path or "").endswith("aws") and "aws-cli/2" in aws_version)
    add("aws-cli-v2", aws_v2, f"{aws_path or 'missing'} ({aws_version}); v2 required")
    add("aws-profile", bool(profile), f"AWS_PROFILE/--aws-profile={profile or 'missing'}")
    add("terraform-dir", bool(ctx.terraform_dir and ctx.terraform_dir.is_dir()), str(ctx.terraform_dir))
    backend_ok = bool(ctx.backend_hcl and ctx.backend_hcl.is_file())
    add("backend-hcl", backend_ok,
        f"{ctx.backend_hcl} exists={backend_ok}; create ignored copy from {ctx.backend_example} after approved bootstrap")
    if backend_ok and ctx.backend_hcl is not None:
        try:
            backend = parse_backend_hcl(ctx.backend_hcl)
            key_ok = backend.get("key") == ctx.state_key
            placeholder = any("<" in value or "REPLACE" in value.upper() for value in backend.values())
            add("backend-state-key", key_ok, f"backend key={backend.get('key', '<missing>')} expected={ctx.state_key}")
            add("backend-placeholders", not placeholder, "no <...>/REPLACE placeholders in backend.hcl" if not placeholder else "backend.hcl still has placeholders")
        except OSError as error:
            add("backend-state-key", False, f"cannot read backend.hcl: {error}")
    else:
        add("backend-state-key", False, "backend.hcl missing")
        add("backend-placeholders", False, "backend.hcl missing")

    static_ready = account_ok and bool(profile) and aws_v2
    if static_ready and aws_path:
        env = os.environ.copy()
        env.update({"AWS_PROFILE": profile or "", "AWS_REGION": ctx.region, "AWS_DEFAULT_REGION": ctx.region,
                    "AWS_PAGER": "", "AWS_EC2_METADATA_DISABLED": "true"})
        try:
            completed = run_command(
                [aws_path, "sts", "get-caller-identity", "--profile", profile or "", "--region", ctx.region, "--output", "json"],
                env=env, timeout=30, check=False,
            )
            if completed.returncode != 0:
                add("sts-identity", False, f"aws sts get-caller-identity failed: {(completed.stderr or completed.stdout).strip()[-400:]}")
            else:
                identity = json.loads(completed.stdout)
                account = str(identity.get("Account", ""))
                arn = str(identity.get("Arn", ""))
                if account != expected_account:
                    add("sts-identity", False, f"account mismatch: actual={account}, expected={expected_account}")
                elif arn.endswith(":root"):
                    add("sts-identity", False, f"root identity is refused: {arn}")
                else:
                    add("sts-identity", True, f"account={account}; arn={arn}")
                    live = {"account": account, "arn": arn, "user_id": str(identity.get("UserId", "")),
                            "profile": profile, "region": ctx.region}
        except (json.JSONDecodeError, ExecutionError) as error:
            add("sts-identity", False, f"could not verify account: {error}")
    else:
        add("sts-identity", False, "skipped: need approved account guard, AWS profile and AWS CLI v2")
    return items, live


def ensure_cloud_preflight(ctx: EnvContext, args: argparse.Namespace, allow_write: bool,
                           require_future_expiry: bool = True) -> dict[str, Any]:
    if allow_write:
        require_cloud_write(ctx)
    require_cloud_read(ctx, args, write_implies_read=allow_write)
    items, live = cloud_check_items(ctx, args, require_future_expiry=require_future_expiry)
    failures = [item for item in items if not item.get("passed")]
    if failures or live is None:
        details = "; ".join(f"{item['name']}: {item['detail']}" for item in failures)
        raise ExecutionError(f"cloud preflight failed (no mutation): {details or 'live identity unavailable'}")
    return live


def cloud_account_last4(live: dict[str, Any]) -> str:
    return str(live.get("account", ""))[-4:]


def terraform_env(ctx: EnvContext) -> dict[str, str]:
    env = os.environ.copy()
    env.update({
        "TF_IN_AUTOMATION": "1", "TF_INPUT": "0", "CHECKPOINT_DISABLE": "1",
        "AWS_REGION": ctx.region, "AWS_DEFAULT_REGION": ctx.region,
        "AWS_PAGER": "", "AWS_EC2_METADATA_DISABLED": "true",
    })
    if ctx.aws_profile:
        env["AWS_PROFILE"] = ctx.aws_profile
    return env


def run_terraform(ctx: EnvContext, tf_args: list[str], timeout: int = 900, check: bool = True) -> subprocess.CompletedProcess[str]:
    if not ctx.terraform_dir:
        raise ExecutionError("terraform directory is not configured for this environment")
    terraform_path, _ = tool_version("terraform")
    if not terraform_path:
        raise ExecutionError("terraform CLI not found on PATH")
    return run_command([terraform_path, f"-chdir={ctx.terraform_dir}", *tf_args],
                       env=terraform_env(ctx), timeout=timeout, check=check)


def terraform_init(ctx: EnvContext) -> None:
    if not ctx.backend_hcl or not ctx.backend_hcl.is_file():
        raise ExecutionError(f"missing backend config: {ctx.backend_hcl}")
    run_terraform(ctx, ["init", "-input=false", f"-backend-config={ctx.backend_hcl}", "-no-color"], timeout=300)


def terraform_plan(ctx: EnvContext, destroy: bool = False, out_file: Path | None = None) -> subprocess.CompletedProcess[str]:
    tf_args = ["plan", "-input=false", "-lock-timeout=60s", "-no-color"]
    if destroy:
        tf_args.append("-destroy")
    if out_file is not None:
        tf_args.extend(["-out", str(out_file)])
    return run_terraform(ctx, tf_args, timeout=900)


def terraform_show_plan(ctx: EnvContext, plan_file: Path) -> str:
    completed = run_terraform(ctx, ["show", "-no-color", str(plan_file)], timeout=120)
    return completed.stdout or ""


def terraform_apply_plan(ctx: EnvContext, plan_file: Path) -> subprocess.CompletedProcess[str]:
    return run_terraform(ctx, ["apply", "-input=false", "-lock-timeout=60s", "-no-color", str(plan_file)], timeout=1800)


def terraform_outputs(ctx: EnvContext) -> dict[str, Any]:
    completed = run_terraform(ctx, ["output", "-json", "-no-color"], timeout=120)
    try:
        raw = json.loads(completed.stdout or "{}")
    except json.JSONDecodeError as error:
        raise ExecutionError(f"terraform output -json is invalid JSON: {error}") from error
    return {key: value.get("value") for key, value in raw.items() if isinstance(value, dict)}


def new_plan_file(ctx: EnvContext, action: str) -> Path:
    ctx.plans_dir.mkdir(parents=True, exist_ok=True)
    os.chmod(ctx.plans_dir, 0o700)
    path = ctx.plans_dir / f"{action}-{utc_stamp()}.tfplan"
    return path


def safe_remove_plan(ctx: EnvContext, plan_file: Path | None) -> None:
    if plan_file and plan_file.exists():
        try:
            plan_file.unlink()
        except OSError:
            pass


def plan_summary(plan_text: str) -> dict[str, Any]:
    lines = plan_text.splitlines()
    return {
        "sha256": hashlib.sha256(plan_text.encode("utf-8")).hexdigest(),
        "line_count": len(lines),
        "resource_actions": sum(1 for line in lines if line.startswith("  # ") and " will be " in line),
        "plan_tail": lines[-12:],
    }


def aws_cli_path() -> str:
    path, version = tool_version("aws")
    if not path or "aws-cli/2" not in version:
        raise ExecutionError("AWS CLI v2 is required but not found on PATH")
    return path


def aws_env(ctx: EnvContext, profile: str) -> dict[str, str]:
    env = os.environ.copy()
    env.update({
        "AWS_PROFILE": profile,
        "AWS_REGION": ctx.region,
        "AWS_DEFAULT_REGION": ctx.region,
        "AWS_PAGER": "",
        "AWS_EC2_METADATA_DISABLED": "true",
    })
    return env


def run_aws(ctx: EnvContext, profile: str, service_args: list[str], timeout: int = 45,
            check: bool = True) -> subprocess.CompletedProcess[str]:
    command = [aws_cli_path(), *service_args, "--profile", profile, "--region", ctx.region, "--output", "json"]
    return run_command(command, env=aws_env(ctx, profile), timeout=timeout, check=check)


def run_policy_aws_command(ctx: EnvContext, profile: str, command_text: str, account: str,
                           timeout: int = 45) -> subprocess.CompletedProcess[str]:
    substituted = command_text.replace("{region}", ctx.region).replace("{account}", account)
    tokens = shlex.split(substituted)
    reason = forbidden_policy_command(tokens)
    if reason:
        raise ExecutionError(f"refused policy command: {reason}")
    # Normalize away embedded --region/--output pairs; keep --query and service args.
    normalized: list[str] = []
    skip_next = False
    for token in tokens[1:]:
        if skip_next:
            skip_next = False
            continue
        if token in {"--region", "--output"}:
            skip_next = True
            continue
        normalized.append(token)
    command = [aws_cli_path(), *normalized, "--profile", profile, "--region", ctx.region, "--output", "json"]
    return run_command(command, env=aws_env(ctx, profile), timeout=timeout, check=False)


def result_count(data: Any) -> int:
    if data is None:
        return 0
    if isinstance(data, list):
        return len(data)
    if isinstance(data, dict):
        if not data:
            return 0
        preferred = (
            "ResourceTagMappingList", "Keys", "Aliases", "SecretList", "items", "repositories",
            "TableNames", "Backups", "BackupSummaries", "DBInstances", "DBSnapshots",
            "DBInstanceAutomatedBackups", "LoadBalancers", "NatGateways", "Addresses",
            "SecurityGroups", "VpcEndpoints", "Vpcs", "NetworkInterfaces", "logGroups",
            "MetricAlarms", "DashboardEntries", "Budgets", "HostedZones",
            "CertificateSummaryList", "ApplicationSummaries", "Reservations",
        )
        for key in preferred:
            if key in data and isinstance(data[key], list):
                return len(data[key])
        return sum(len(value) for value in data.values() if isinstance(value, list))
    return 1


def cloud_smoke(ctx: EnvContext, profile: str, outputs: dict[str, Any]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    edge_url = outputs.get("edge_api_invoke_url")
    if outputs.get("edge_enabled") and edge_url:
        base = str(edge_url).rstrip("/")
        health = http_get(f"{base}/health", timeout=15.0)
        results.append({
            "name": "edge-health",
            "url": f"{base}/health",
            "status": health["status"],
            "passed": health["status"] == 200,
            "detail": "GET /health should return 200 from internal ALB route" if health["status"] == 200
            else f"unexpected status/error: {health.get('error') or health.get('text')}",
        })
        protected = http_get(f"{base}/v1/products", timeout=15.0)
        results.append({
            "name": "edge-jwt-missing-token",
            "url": f"{base}/v1/products",
            "status": protected["status"],
            "passed": protected["status"] in {401, 403},
            "detail": "protected route must reject a missing token with 401/403; no token or secret is used or printed",
        })
    else:
        results.append({
            "name": "edge-smoke",
            "url": None,
            "status": None,
            "passed": None,
            "detail": "edge_enabled is false/null; edge HTTP smoke skipped (not a pass). Live 429/rate-limit proof is reference 47 only.",
        })
    return results

# ---------------------------------------------------------------------------
# Residual inventory (local and live AWS read-only)
# ---------------------------------------------------------------------------

def collect_cloud_residual(ctx: EnvContext, profile: str, live: dict[str, Any]) -> dict[str, Any]:
    account = str(live["account"])
    rows: list[dict[str, Any]] = []
    unknown_errors: list[str] = []

    for category in ctx.policy["residual_categories"]:
        owner = category["owner"]
        billing = category["billing"]
        if not category["commands"]:
            rows.append({
                "id": category["id"],
                "title": category["title"],
                "owner": owner,
                "billing": billing,
                "status": "MANUAL_REVIEW",
                "expected": False,
                "detail": "No AWS API discovery command exists for this external/SaaS category.",
                "manual_action": category["manual_action"],
            })
            continue
        found_count = 0
        unknown = False
        details: list[str] = []
        for command_text in category["commands"]:
            command_tokens = shlex.split(command_text)
            operation = "aws " + " ".join(command_tokens[1:3]) if len(command_tokens) >= 3 else "invalid-command"
            try:
                completed = run_policy_aws_command(ctx, profile, command_text, account)
            except Exception as error:
                unknown = True
                details.append(f"{operation}: error {error}")
                continue
            if completed.returncode != 0:
                unknown = True
                error_tail = (completed.stderr or completed.stdout or "").strip()[-260:]
                details.append(f"{operation}: exit {completed.returncode} {error_tail}")
                continue
            stdout = (completed.stdout or "").strip()
            try:
                data = json.loads(stdout) if stdout else None
            except json.JSONDecodeError:
                unknown = True
                details.append(f"{operation}: non-JSON output (len={len(stdout)})")
                continue
            count = result_count(data)
            found_count += count
            details.append(f"{operation}: {count} item(s)")
        if found_count > 0:
            status = "FOUND"
        elif unknown:
            status = "UNKNOWN"
        else:
            status = "CLEAN"
        rows.append({
            "id": category["id"],
            "title": category["title"],
            "owner": owner,
            "billing": billing,
            "status": status,
            "expected": False,
            "detail": "; ".join(details),
            "manual_action": category["manual_action"],
        })

    missing_protected = [str(path) for path in ctx.protected_paths if not path.exists()]
    rows.append({
        "id": "protected-source",
        "title": "Source, IaC and course evidence preserved",
        "owner": "course learner / repository maintainer",
        "billing": "repository storage only; never destroyed by env down",
        "status": "CLEAN" if not missing_protected else "UNKNOWN",
        "expected": True,
        "detail": f"{len(ctx.protected_paths)} protected paths present" if not missing_protected
        else f"missing protected paths: {missing_protected}",
        "manual_action": "Never remove source/IaC/evidence; only manage disposable cloud resources.",
    })

    backend_key = None
    backend_bucket_last4 = None
    if ctx.backend_hcl and ctx.backend_hcl.is_file():
        try:
            backend = parse_backend_hcl(ctx.backend_hcl)
            backend_key = backend.get("key")
            bucket = backend.get("bucket", "")
            backend_bucket_last4 = bucket[-4:] if bucket else None
        except OSError:
            pass
    rows.append({
        "id": "state-backend",
        "title": "Remote Terraform state backend (retained by design)",
        "owner": "course-platform",
        "billing": "S3 storage/requests + KMS key (small ongoing cost; intentional retention)",
        "status": "FOUND",
        "expected": True,
        "detail": f"state key={backend_key or ctx.state_key}; bucket ending {backend_bucket_last4 or 'unknown'}; preserved by env down",
        "manual_action": "Keep while the environment or its history is needed; delete bootstrap state bucket/KMS only with separate approval after all environments are gone.",
    })

    return {
        "generated_at": utc_now(),
        "environment": ctx.name,
        "target": "cloud",
        "workspace": ctx.workspace,
        "region": ctx.region,
        "account_last4": account[-4:],
        "profile_last4": str(live.get("arn", ""))[-4:],
        "cloud_executed": True,
        "rows": rows,
        "summary": summarize_rows(rows),
        "billing_lag_hours": ctx.policy["cloud"]["billing_lag_hours"],
        "settlement_note": ctx.policy["cloud"]["settlement_note"],
        "zero_cost_claimed": False,
        "note": "AWS read-only discovery and MANUAL_REVIEW items are not proof of zero residual; third-party SaaS, Confluent and delayed billing require human follow-up.",
    }


def print_residual_report(report: dict[str, Any]) -> None:
    print(f"Residual report for {report['environment']} (target={report['target']}, region={report.get('region', 'local')})")
    if report["target"] == "cloud":
        print(f"Account guard verified (last4={report.get('account_last4')}); billing lag mentioned: {report.get('billing_lag_hours')}h")
    print("ID | Status | Expected | What exists / detail | Owner | Billing impact | Manual action")
    for row in report["rows"]:
        expected = "yes" if row.get("expected") else "no"
        detail = str(row.get("detail", "")).replace("\n", " ")[:220]
        print(f"{row['id']} | {row['status']} | {expected} | {detail} | {row['owner']} | {row['billing']} | {row['manual_action']}")
    summary = report["summary"]
    print(
        f"Summary: FOUND={summary['found']} CLEAN={summary['clean']} UNKNOWN={summary['unknown']} "
        f"MANUAL_REVIEW={summary['manual_review']} unexpected={summary['unexpected']}"
    )
    print(report["settlement_note"])
    print("IMPORTANT: zero provider cost is NOT claimed. Cleanup can still leave billing/usage lag and external SaaS charges.")


def cloud_ecs_status(ctx: EnvContext, profile: str, cluster: str) -> dict[str, Any]:
    listed = run_aws(ctx, profile, ["ecs", "list-services", "--cluster", cluster])
    arns = json.loads(listed.stdout or "{}").get("serviceArns", [])
    if not arns:
        return {"cluster": cluster, "services": []}
    services: list[dict[str, Any]] = []
    for offset in range(0, len(arns), 10):
        chunk = arns[offset:offset + 10]
        described = run_aws(ctx, profile, ["ecs", "describe-services", "--cluster", cluster, "--services", *chunk])
        for service in json.loads(described.stdout or "{}").get("services", []):
            services.append({
                "name": service.get("serviceName"),
                "status": service.get("status"),
                "desired": service.get("desiredCount"),
                "running": service.get("runningCount"),
                "pending": service.get("pendingCount"),
            })
    return {"cluster": cluster, "services": services}

# ---------------------------------------------------------------------------
# Command handlers: check, plan, up
# ---------------------------------------------------------------------------

def cmd_check(ctx: EnvContext, args: argparse.Namespace) -> int:
    print_environment(ctx, cloud_expected_account(ctx, args) if ctx.is_cloud else None)
    if not ctx.is_cloud:
        items = local_check_items(ctx)
        print_checks("Local lifecycle checks (read-only, no cloud):", items)
        print("env check: " + ("PASS" if all(item.get("passed") for item in items) else "FAIL"))
        return 0 if all(item.get("passed") for item in items) else 5
    require_cloud_read(ctx, args)
    items, live = cloud_check_items(ctx, args, require_future_expiry=True)
    print_checks("Cloud lifecycle checks (read-only; ALLOW_CLOUD_READ guard enabled):", items)
    if live:
        print(f"Verified live identity: account={live['account']} arn={live['arn']} region={live['region']}")
    passed = all(item.get("passed") for item in items) and live is not None
    print("env check: " + ("PASS" if passed else "FAIL"))
    return 0 if passed else 5


def cmd_plan(ctx: EnvContext, args: argparse.Namespace) -> int:
    if not ctx.is_cloud:
        state = None
        state_error = None
        try:
            state = read_local_state(ctx)
        except ExecutionError as error:
            state_error = str(error)
        port = int(getattr(args, "port", None) or (state.get("port") if state else 0) or ctx.policy["local"]["default_port"])
        print_environment(ctx)
        if state_error:
            print(f"WARNING: {state_error}")
        for line in local_plan_lines(ctx, state, port):
            print(line)
        return 0

    live = ensure_cloud_preflight(ctx, args, allow_write=False, require_future_expiry=True)
    print_environment(ctx, live["account"], live["account"])
    print("Plan preview (read-only): terraform init + terraform plan against the approved backend; no apply/destroy.")
    print("Cost: Terraform has no native cost estimate here; Infracost is not invoked. Use the approved AWS budget/Pricing Calculator and review the plan.")
    terraform_init(ctx)
    completed = terraform_plan(ctx, destroy=False, out_file=None)
    plan_text = completed.stdout or ""
    print(plan_text)
    summary = plan_summary(plan_text)
    evidence = save_evidence(ctx, "plan", {
        "action": "plan-preview",
        "cloud_read_executed": True,
        "cloud_mutation_executed": False,
        "account_last4": cloud_account_last4(live),
        "plan": summary,
        "cost_estimate": "not available from Terraform CLI; no cost tool invoked",
        "note": "Read-only Terraform plan against the approved backend; nothing applied.",
    })
    print(f"Plan evidence saved: {evidence}")
    return 0


def cmd_up(ctx: EnvContext, args: argparse.Namespace) -> int:
    if not ctx.is_cloud:
        state = None
        state_error = None
        try:
            state = read_local_state(ctx)
        except ExecutionError as error:
            state_error = str(error)
        port = int(getattr(args, "port", None) or (state.get("port") if state else 0) or ctx.policy["local"]["default_port"])
        print_environment(ctx)
        if state_error:
            raise ExecutionError(state_error)
        for line in local_plan_lines(ctx, state, port):
            print(line)
        require_typed_confirmation(ctx, getattr(args, "confirm", None), "up")
        if state and state.get("status") == "running":
            if not probe_is_owned(state):
                raise ExecutionError(
                    f"state says running but pid {state.get('pid')} is not verified as this environment's probe; refusing to start or signal"
                )
            smoke = smoke_local(ctx, state)
            print_checks("Local smoke tests:", smoke)
            passed = all(item.get("passed") for item in smoke)
            evidence = save_evidence(ctx, "up", {
                "action": "already-running",
                "cloud_executed": False,
                "state_file": str(ctx.state_file),
                "pid": state.get("pid"),
                "port": state.get("port"),
                "smoke": smoke,
                "status": "healthy" if passed else "smoke-failed",
            })
            print(f"Evidence saved: {evidence}")
            return 0 if passed else 5
        # A stale/mismatched live pid is never killed automatically.
        if probe_is_owned(state):
            raise ExecutionError("probe unexpectedly running; rerun status")
        if ctx.runtime_dir.exists():
            remove_tree_safe(ctx.runtime_dir, ctx.state_root)
        new_state = start_local_probe(ctx, port)
        smoke = smoke_local(ctx, new_state)
        print_checks("Local smoke tests:", smoke)
        passed = all(item.get("passed") for item in smoke)
        evidence = save_evidence(ctx, "up", {
            "action": "started",
            "cloud_executed": False,
            "state_file": str(ctx.state_file),
            "pid": new_state["pid"],
            "port": new_state["port"],
            "smoke": smoke,
            "status": "healthy" if passed else "smoke-failed",
        })
        print(f"Environment {ctx.name} is up: pid={new_state['pid']} url=http://{new_state['host']}:{new_state['port']}")
        print(f"Evidence saved: {evidence}")
        return 0 if passed else 5

    live = ensure_cloud_preflight(ctx, args, allow_write=True, require_future_expiry=True)
    print_environment(ctx, live["account"], live["account"])
    print("Cloud up: Terraform init -> plan -> show plan -> typed confirmation -> apply reviewed plan -> smoke -> evidence.")
    print("Cost: no Terraform-native cost estimate; billing can lag and residual resources may keep billing.")
    terraform_init(ctx)
    plan_file = new_plan_file(ctx, "up")
    plan_text = ""
    try:
        terraform_plan(ctx, destroy=False, out_file=plan_file)
        if plan_file.exists():
            os.chmod(plan_file, 0o600)
        plan_text = terraform_show_plan(ctx, plan_file)
        print(plan_text)
        summary = plan_summary(plan_text)
        require_typed_confirmation(ctx, getattr(args, "confirm", None), "apply")
        try:
            apply_result = terraform_apply_plan(ctx, plan_file)
        except ExecutionError as error:
            save_evidence(ctx, "up", {
                "action": "apply-failed",
                "cloud_read_executed": True,
                "cloud_mutation_attempted": True,
                "account_last4": cloud_account_last4(live),
                "plan": summary,
                "error": str(error)[-800:],
            })
            raise
    finally:
        safe_remove_plan(ctx, plan_file)

    apply_output = apply_result.stdout or ""
    apply_tail = apply_output[-800:]
    try:
        outputs = terraform_outputs(ctx)
        smoke = cloud_smoke(ctx, live["profile"], outputs)
    except ExecutionError as error:
        save_evidence(ctx, "up", {
            "action": "apply-succeeded-smoke-error",
            "cloud_mutation_attempted": True,
            "account_last4": cloud_account_last4(live),
            "plan": summary,
            "apply_tail": apply_tail,
            "apply_output_sha256": hashlib.sha256(apply_output.encode("utf-8")).hexdigest(),
            "error": str(error)[-800:],
        })
        raise
    print_checks("Cloud smoke tests:", smoke)
    passed = checks_ok(smoke)
    evidence = save_evidence(ctx, "up", {
        "action": "apply-succeeded",
        "cloud_read_executed": True,
        "cloud_mutation_attempted": True,
        "account_last4": cloud_account_last4(live),
        "plan": summary,
        "apply_tail": apply_tail,
        "apply_output": apply_output,
        "apply_output_sha256": hashlib.sha256(apply_output.encode("utf-8")).hexdigest(),
        "selected_outputs": {
            key: outputs.get(key) for key in (
                "runtime_enabled", "runtime_service_count", "target_group_count",
                "internal_alb_enabled", "public_alb_enabled", "edge_enabled",
                "observability_alarm_count", "observability_dashboard_name",
            )
        },
        "smoke": smoke,
        "status": "applied-smoke-passed" if passed else "applied-smoke-failed",
    })
    print(f"Applied plan; evidence saved: {evidence}")
    return 0 if passed else 5

# ---------------------------------------------------------------------------
# Command handlers: status, logs, test
# ---------------------------------------------------------------------------

def cmd_status(ctx: EnvContext, args: argparse.Namespace) -> int:
    if not ctx.is_cloud:
        print_environment(ctx)
        try:
            state = read_local_state(ctx)
        except ExecutionError as error:
            print(f"Status: CORRUPT — {error}")
            return 5
        if state is None:
            print("Status: NOT_CREATED (no state ledger yet; run env plan/up)")
            print(f"Evidence directory: {ctx.evidence_dir} (exists={ctx.evidence_dir.is_dir()})")
            return 0
        owned = probe_is_owned(state)
        print(f"Ledger status: {state.get('status')} (recorded pid={state.get('pid')}, owned_probe_alive={owned})")
        print(f"Started: {state.get('started_at')}  Stopped: {state.get('stopped_at')}")
        print(f"Endpoint: http://{state.get('host', ctx.policy['local']['host'])}:{state.get('port')} (loopback only)")
        if owned:
            base = f"http://{state.get('host', ctx.policy['local']['host'])}:{state.get('port')}"
            for path in ("/health/live", "/health/ready"):
                response = http_get(base + path, timeout=2.0)
                print(f"Health {path}: HTTP {response['status']} body={json.dumps(response.get('json'), sort_keys=True)}")
        elif state.get("status") == "running":
            print("Health: DEGRADED — state says running but process ownership could not be verified")
        else:
            print("Health: DOWN (environment stopped; evidence retained)")
        evidence_count = len(list(ctx.evidence_dir.glob("*.json"))) if ctx.evidence_dir.is_dir() else 0
        runtime_exists = ctx.runtime_dir.exists()
        retained_count = len(list(ctx.retained_dir.iterdir())) if ctx.retained_dir.is_dir() else 0
        print(f"Runtime directory: exists={runtime_exists} path={ctx.runtime_dir}")
        print(f"Retained synthetic data snapshots: {retained_count} under {ctx.retained_dir}")
        print(f"Evidence files: {evidence_count} under {ctx.evidence_dir}")
        print("Account/region/project: local/local-sandbox/environment-lifecycle (no cloud account queried)")
        return 0

    live = ensure_cloud_preflight(ctx, args, allow_write=False, require_future_expiry=False)
    print_environment(ctx, live["account"], live["account"])
    terraform_init(ctx)
    outputs = terraform_outputs(ctx)
    print("Current account/region/workspace/state key:")
    print(f"  account={live['account']} region={ctx.region} workspace={ctx.workspace} state_key={ctx.state_key}")
    print("Selected Terraform outputs:")
    keys = (
        "environment", "aws_region", "aws_account_id", "vpc_id", "runtime_enabled",
        "runtime_service_count", "runtime_desired_counts", "runtime_assign_public_ip",
        "target_group_count", "internal_alb_enabled", "internal_alb_scheme",
        "public_alb_enabled", "public_alb_scheme", "edge_enabled", "edge_api_invoke_url",
        "edge_waf_rate_limit", "edge_critical_waf_rate_limit", "observability_alarm_count",
        "observability_dashboard_name", "observability_sns_topic_arn", "bucket_count",
        "rds_publicly_accessible", "dynamodb_table_name", "runtime_cluster_name",
    )
    for key in keys:
        if key in outputs:
            value = outputs.get(key)
            print(f"  {key}={value}")
    inventory = run_aws(ctx, live["profile"], [
        "resourcegroupstaggingapi", "get-resources", "--tag-filters", "Key=env,Values=aws-dev",
    ], timeout=60)
    tag_data = json.loads(inventory.stdout or "{}")
    resources = tag_data.get("ResourceTagMappingList", [])
    print(f"Tagged resource inventory (env=aws-dev): {len(resources)} resource(s) returned by Resource Groups Tagging API")
    cluster = outputs.get("runtime_cluster_name")
    if cluster:
        ecs = cloud_ecs_status(ctx, live["profile"], str(cluster))
        print(f"ECS service health in {cluster}:")
        for service in ecs["services"]:
            print(f"  {service['name']}: status={service['status']} desired={service['desired']} running={service['running']} pending={service['pending']}")
    else:
        print("ECS service health: runtime_cluster_name is null/false (runtime not enabled in this state).")
    print(f"Local lifecycle ledger: {ctx.state_file} (exists={ctx.state_file.is_file()})")
    return 0


def cmd_logs(ctx: EnvContext, args: argparse.Namespace) -> int:
    lines = int(getattr(args, "lines", None) or ctx.policy["local"]["log_tail_lines"])
    if not (1 <= lines <= 500):
        raise UsageError("--lines must be between 1 and 500")
    if not ctx.is_cloud:
        if not ctx.log_file.is_file():
            raise ExecutionError(f"no local probe log yet: {ctx.log_file} (run env up first)")
        text = tail_file(ctx.log_file, lines)
        print(f"Local probe log ({ctx.log_file}), last {lines} line(s):")
        print(text if text else "<empty>")
        return 0

    live = ensure_cloud_preflight(ctx, args, allow_write=False, require_future_expiry=False)
    since_minutes = int(getattr(args, "since_minutes", 15) or 15)
    if not (1 <= since_minutes <= 24 * 60):
        raise UsageError("--since-minutes must be between 1 and 1440")
    service = str(getattr(args, "service", "all") or "all")
    services = list(ctx.policy["cloud"]["service_names"])
    if service != "all" and service not in services:
        raise UsageError(f"unknown --service {service!r}; choose one of {services} or all")
    selected = services if service == "all" else [service]
    terraform_init(ctx)
    outputs = terraform_outputs(ctx)
    shown_log_groups = outputs.get("log_group_names")
    groups: dict[str, str] = {}
    if isinstance(shown_log_groups, dict):
        for name in services:
            value = shown_log_groups.get(name)
            if isinstance(value, str) and value:
                groups[name] = value
    for name in services:
        groups.setdefault(name, f"{ctx.policy['cloud']['log_group_prefix']}/{name}")
    start_ms = int(time.time() * 1000) - since_minutes * 60 * 1000
    had_error = False
    print(f"CloudWatch logs for {ctx.name} (account last4={cloud_account_last4(live)}, region={ctx.region}, since={since_minutes}m):")
    for name in selected:
        group = groups[name]
        print(f"--- {name}: {group} ---")
        completed = run_aws(ctx, live["profile"], [
            "logs", "filter-log-events", "--log-group-name", group,
            "--start-time", str(start_ms), "--limit", str(lines),
        ], timeout=60, check=False)
        if completed.returncode != 0:
            had_error = True
            print(f"  [ERROR] {(completed.stderr or completed.stdout or '').strip()[-500:]}")
            continue
        try:
            events = json.loads(completed.stdout or "{}").get("events", [])
        except json.JSONDecodeError:
            had_error = True
            print("  [ERROR] non-JSON logs response")
            continue
        events = sorted(events, key=lambda event: event.get("timestamp", 0))[-lines:]
        if not events:
            print("  (no events in window)")
        for event in events:
            stamp = datetime.fromtimestamp(int(event.get("timestamp", 0)) / 1000, tz=timezone.utc).isoformat()
            message = str(event.get("message", "")).replace("\n", " ")[:800]
            print(f"  {stamp} {message}")
    return 0 if not had_error else 5


def run_unit_tests() -> dict[str, Any]:
    tests_dir = PROJECT_ROOT / "tests"
    if not tests_dir.is_dir():
        return {"name": "unit-tests", "passed": False, "detail": f"tests directory missing: {tests_dir}"}
    completed = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(tests_dir), "-p", "test_*.py"],
        cwd=str(PROJECT_ROOT), capture_output=True, text=True, timeout=300, check=False,
    )
    combined = ((completed.stdout or "") + "\n" + (completed.stderr or "")).strip()
    tail = combined[-700:]
    summary_line = next((line for line in reversed(combined.splitlines()) if line.startswith("Ran ")), "")
    return {
        "name": "unit-tests",
        "passed": completed.returncode == 0,
        "detail": f"exit={completed.returncode}; {summary_line}" if completed.returncode == 0
        else f"exit={completed.returncode}; {tail}",
    }


def cmd_test(ctx: EnvContext, args: argparse.Namespace) -> int:
    suite = str(getattr(args, "suite", "smoke") or "smoke")
    if suite == "all":
        selected = ["unit", "contract", "smoke"]
    elif suite == "integration":
        selected = ["contract", "smoke"]
    else:
        selected = [suite]
    results: list[dict[str, Any]] = []
    cloud_read_executed = False
    cloud_mutation_executed = False

    if "unit" in selected:
        results.append(run_unit_tests())
    if "contract" in selected:
        contract_items = run_contract_checks(ctx)
        for item in contract_items:
            results.append({"name": f"contract/{item['name']}", "passed": item["passed"], "detail": item["detail"]})

    if "smoke" in selected:
        if not ctx.is_cloud:
            try:
                state = read_local_state(ctx)
            except ExecutionError as error:
                results.append({"name": "smoke/preconditions", "passed": False, "detail": str(error)})
                state = None
            if state is None:
                results.append({
                    "name": "smoke/preconditions",
                    "passed": False,
                    "detail": "environment is not running (run env up first; smoke does not start it)",
                })
            elif not probe_is_owned(state):
                results.append({
                    "name": "smoke/preconditions",
                    "passed": False,
                    "detail": "state says running but probe ownership is not verified",
                })
            else:
                results.extend(smoke_local(ctx, state))
        else:
            live = ensure_cloud_preflight(ctx, args, allow_write=False, require_future_expiry=False)
            cloud_read_executed = True
            terraform_init(ctx)
            outputs = terraform_outputs(ctx)
            results.extend(cloud_smoke(ctx, live["profile"], outputs))

    print_environment(ctx, cloud_expected_account(ctx, args) if ctx.is_cloud else None)
    print("Suite selection: unit=unit tests; contract=policy/tag/contract checks; smoke=live health checks; integration=contract+smoke; all=unit+contract+smoke.")
    print_checks(f"Selected tests for {ctx.name} (suite={suite}, selected={','.join(selected)}):", results)
    passed = all(item.get("passed") is not False for item in results)
    evidence = save_evidence(ctx, "test", {
        "action": "test",
        "suite": suite,
        "cloud_read_executed": cloud_read_executed,
        "cloud_mutation_executed": cloud_mutation_executed,
        "results": results,
        "status": "passed" if passed else "failed",
        "note": "Live 429/rate-limit and valid-token JWT smoke are not run here; see reference 47.",
    })
    print(f"Test evidence saved: {evidence}")
    return 0 if passed else 5

# ---------------------------------------------------------------------------
# Command handlers: down, residual-check
# ---------------------------------------------------------------------------

def cmd_down(ctx: EnvContext, args: argparse.Namespace) -> int:
    if not ctx.is_cloud:
        print_environment(ctx)
        state = read_local_state(ctx)
        print(f"Destroy plan for {ctx.name} (local-demo):")
        print(f"  - Recorded state: {(state or {}).get('status', 'not created')}, pid={(state or {}).get('pid')}")
        print("  - Stop only this environment's owned loopback probe after verifying its instance token.")
        if ctx.persistence == "retain-demo-data":
            print(f"  - Preserve synthetic data by moving it to {ctx.retained_dir}/<timestamp> (local disk only).")
        else:
            print("  - Delete disposable runtime logs/data for ephemeral-demo.")
        print(f"  - Preserve source, IaC, lifecycle policy, evidence ({ctx.evidence_dir}) and retained-data/ from earlier runs.")
        print(f"  - Runtime directory targeted for removal: {ctx.runtime_dir}")
        print("  - Run residual check and report leftovers; local check makes no cloud/zero-cost claim.")
        require_typed_confirmation(ctx, getattr(args, "confirm", None), "down")
        had_state = state is not None
        cleanup = run_local_cleanup(ctx, state)
        updated = dict(state or {})
        updated.update({
            "schema_version": 1,
            "environment": ctx.name,
            "target": "local",
            "workspace": ctx.workspace,
            "region": "local",
            "account": "local-only-no-cloud",
            "persistence_profile": ctx.persistence,
            "tags": ctx.tags,
            "state_key": ctx.state_key,
            "status": "down",
            "pid": None,
            "port": updated.get("port"),
            "host": updated.get("host", ctx.policy["local"]["host"]),
            "stopped_at": utc_now(),
            "runtime_dir": str(ctx.runtime_dir),
            "log_file": str(ctx.log_file),
            "data_dir": str(ctx.data_dir),
            "evidence_dir": str(ctx.evidence_dir),
            "last_retained_path": cleanup["retained_path"],
            "tool_version": VERSION,
        })
        if had_state or cleanup["retained_path"]:
            write_json_atomic(ctx.state_file, updated)
        report = local_residual_report(ctx, updated if ctx.state_file.is_file() else None)
        print_residual_report(report)
        evidence = save_evidence(ctx, "down", {
            "action": "down",
            "cloud_executed": False,
            "actions": cleanup["actions"],
            "retained_path": cleanup["retained_path"],
            "residual": report,
            "status": "down" if report["summary"]["unexpected"] == 0 else "down-residual-found",
            "note": "Local loopback/disk only; source/IaC/evidence/state ledger preserved; no cloud resource touched.",
        })
        print(f"Down evidence saved: {evidence}")
        return 0 if report["summary"]["unexpected"] == 0 else 5

    live = ensure_cloud_preflight(ctx, args, allow_write=True, require_future_expiry=False)
    print_environment(ctx, live["account"], live["account"])
    print("Destroy plan (Terraform plan -destroy over only this environment's state; nothing outside state is targeted):")
    print("  - Disposable cloud resources created by this Terraform environment are destroy targets.")
    print("  - Preserve source, IaC, lifecycle policy, remote state backend and local evidence.")
    print("  - Report retained resources, billing lag and manual follow-up; zero cost is never claimed.")
    terraform_init(ctx)
    plan_file = new_plan_file(ctx, "destroy")
    summary: dict[str, Any] = {}
    try:
        terraform_plan(ctx, destroy=True, out_file=plan_file)
        if plan_file.exists():
            os.chmod(plan_file, 0o600)
        plan_text = terraform_show_plan(ctx, plan_file)
        print(plan_text)
        summary = plan_summary(plan_text)
        require_typed_confirmation(ctx, getattr(args, "confirm", None), "destroy")
        try:
            apply_result = terraform_apply_plan(ctx, plan_file)
        except ExecutionError as error:
            save_evidence(ctx, "down", {
                "action": "destroy-failed",
                "cloud_read_executed": True,
                "cloud_mutation_attempted": True,
                "account_last4": cloud_account_last4(live),
                "plan": summary,
                "error": str(error)[-800:],
                "state_backend_preserved": True,
            })
            raise
    finally:
        safe_remove_plan(ctx, plan_file)

    destroy_output = apply_result.stdout or ""
    destroy_tail = destroy_output[-800:]
    report = collect_cloud_residual(ctx, live["profile"], live)
    evidence = save_evidence(ctx, "down", {
        "action": "destroy-plan-applied",
        "cloud_read_executed": True,
        "cloud_mutation_attempted": True,
        "account_last4": cloud_account_last4(live),
        "plan": summary,
        "destroy_tail": destroy_tail,
        "destroy_output": destroy_output,
        "destroy_output_sha256": hashlib.sha256(destroy_output.encode("utf-8")).hexdigest(),
        "delete_disposable_data": ctx.persistence == "ephemeral-demo",
        "state_backend_preserved": True,
        "residual": report,
        "status": "destroy-applied-residual-review-required",
    })
    print_residual_report(report)
    print(f"Down evidence saved: {evidence}")
    print("Destroy plan applied. This is NOT proof of zero residual or zero cost; review the residual report and billing lag.")
    return 0


def cmd_residual_check(ctx: EnvContext, args: argparse.Namespace) -> int:
    if not ctx.is_cloud:
        state: dict[str, Any] | None = None
        corrupt_error: str | None = None
        try:
            state = read_local_state(ctx)
        except ExecutionError as error:
            corrupt_error = str(error)
        report = local_residual_report(ctx, state)
        if corrupt_error:
            report["rows"] = [row for row in report["rows"] if row["id"] != "state-ledger"]
            report["rows"].insert(0, {
                "id": "state-ledger",
                "title": "Local lifecycle state ledger",
                "owner": "local operator",
                "billing": "none (local disk)",
                "status": "UNKNOWN",
                "expected": False,
                "detail": corrupt_error,
                "manual_action": "Inspect/fix state file manually before running down; no process was signalled.",
            })
            report["summary"] = summarize_rows(report["rows"])
        print_environment(ctx)
        print_residual_report(report)
        if not getattr(args, "no_save", False):
            evidence = save_evidence(ctx, "residual", {
                "action": "residual-check",
                "cloud_executed": False,
                "residual": report,
                "status": "reported",
            })
            print(f"Residual evidence saved: {evidence}")
        return 0

    live = ensure_cloud_preflight(ctx, args, allow_write=False, require_future_expiry=False)
    print_environment(ctx, live["account"], live["account"])
    report = collect_cloud_residual(ctx, live["profile"], live)
    print_residual_report(report)
    if not getattr(args, "no_save", False):
        evidence = save_evidence(ctx, "residual", {
            "action": "residual-check",
            "cloud_read_executed": True,
            "cloud_mutation_executed": False,
            "account_last4": cloud_account_last4(live),
            "residual": report,
            "status": "reported",
        })
        print(f"Residual evidence saved: {evidence}")
    return 0

# ---------------------------------------------------------------------------
# CLI parser and entrypoint
# ---------------------------------------------------------------------------

def add_common_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("-e", "--environment", required=True,
                        help="Explicit allowlisted environment name (local-demo or aws-dev); never defaults.")
    parser.add_argument("--persistence", default=None,
                        help="Persistence profile (local: ephemeral-demo or retain-demo-data; cloud: ephemeral-demo only).")
    parser.add_argument("--region", default=None, help="Cloud region override (cloud only).")
    parser.add_argument("--aws-profile", default=None, help="AWS CLI v2 profile override (cloud only).")
    parser.add_argument("--expected-account", default=None,
                        help="Expected 12-digit AWS account ID (cloud guard; or LIFECYCLE_EXPECTED_ACCOUNT_ID).")
    parser.add_argument("--expiry", default=None, help="Future teardown date YYYY-MM-DD (cloud; or LIFECYCLE_EXPIRY).")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="env",
        description="Named-environment lifecycle: check/plan/up/status/logs/test/down/residual-check. "
                    "Local runs are loopback-only; cloud actions fail closed behind explicit guards.",
    )
    parser.add_argument("--version", action="version", version=f"env-lifecycle {VERSION}")
    parser.add_argument("--state-root", default=None,
                        help="Override lifecycle state root (default: 06_OPERATIONS/environment-lifecycle/.lifecycle or ECOMMERCE_LIFECYCLE_STATE_ROOT).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Read-only environment/tool/identity check.")
    add_common_args(p_check)
    p_check.add_argument("--cloud-read", action="store_true", help="Explicit read-only cloud guard flag (or ALLOW_CLOUD_READ=1).")
    p_check.set_defaults(handler=cmd_check)

    p_plan = sub.add_parser("plan", help="Show exact local plan or read-only Terraform plan preview.")
    add_common_args(p_plan)
    p_plan.add_argument("--cloud-read", action="store_true")
    p_plan.add_argument("--port", type=int, default=None, help="Local probe port override.")
    p_plan.set_defaults(handler=cmd_plan)

    p_up = sub.add_parser("up", help="Validate, show plan, ask typed confirmation, deploy, smoke-test and save evidence.")
    add_common_args(p_up)
    p_up.add_argument("--confirm", default=None, help="Typed environment-name confirmation (interactive prompt otherwise).")
    p_up.add_argument("--port", type=int, default=None, help="Local probe port override.")
    p_up.set_defaults(handler=cmd_up)

    p_status = sub.add_parser("status", help="Show resources, health and account/region/project.")
    add_common_args(p_status)
    p_status.add_argument("--cloud-read", action="store_true")
    p_status.set_defaults(handler=cmd_status)

    p_logs = sub.add_parser("logs", help="Retrieve local probe logs or read-only CloudWatch logs.")
    add_common_args(p_logs)
    p_logs.add_argument("--cloud-read", action="store_true")
    p_logs.add_argument("--lines", type=int, default=None, help="Lines to show (1-500).")
    p_logs.add_argument("--service", default="all", help="Cloud service name or all.")
    p_logs.add_argument("--since-minutes", type=int, default=15, help="Cloud lookback window in minutes.")
    p_logs.set_defaults(handler=cmd_logs)

    p_test = sub.add_parser("test", help="Run selected unit/contract/smoke tests.")
    add_common_args(p_test)
    p_test.add_argument("--suite", choices=("smoke", "unit", "contract", "integration", "all"), default="smoke")
    p_test.add_argument("--cloud-read", action="store_true")
    p_test.set_defaults(handler=cmd_test)

    p_down = sub.add_parser("down", help="Show destroy plan, require typed confirmation, destroy only owned resources, verify residuals.")
    add_common_args(p_down)
    p_down.add_argument("--confirm", default=None, help="Typed environment-name confirmation after plan (interactive prompt otherwise).")
    p_down.set_defaults(handler=cmd_down)

    p_res = sub.add_parser("residual-check", help="Inspect local or AWS retained/billable leftovers with owner/cost/action.")
    add_common_args(p_res)
    p_res.add_argument("--cloud-read", action="store_true")
    p_res.add_argument("--no-save", action="store_true", help="Do not write a local residual evidence file.")
    p_res.set_defaults(handler=cmd_residual_check)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        policy = load_policy()
        state_root = resolve_state_root(args.state_root, policy)
        ctx = build_context(policy, state_root, args)
        return int(args.handler(ctx, args))
    except LifecycleError as error:
        print(f"ERROR [{error.__class__.__name__}] (exit {error.exit_code}): {error}", file=sys.stderr)
        return error.exit_code
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())








