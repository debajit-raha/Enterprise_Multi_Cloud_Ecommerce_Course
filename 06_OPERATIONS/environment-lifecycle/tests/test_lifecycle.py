#!/usr/bin/env python3
"""Offline tests for the environment lifecycle controller.

These tests never call AWS, Terraform cloud operations, Docker, Confluent or any
other paid provider. Local lifecycle tests start only the loopback synthetic probe
on an ephemeral port and stop it during teardown. Cloud tests use either guard
refusals (no executable on PATH) or unittest mocks instead of real AWS calls.
"""

from __future__ import annotations

import argparse
import copy
import io
import json
import os
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import lifecycle as lc

LIFECYCLE_PY = PROJECT_ROOT / "lifecycle.py"
ENV_WRAPPER = PROJECT_ROOT / "bin" / "env"
GITIGNORE = PROJECT_ROOT / ".gitignore"


def free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def clean_env(state_root: Path, extra: dict[str, str] | None = None, keep_path: bool = True) -> dict[str, str]:
    env = os.environ.copy()
    for key in (
        "ALLOW_CLOUD_LIFECYCLE",
        "ALLOW_CLOUD_READ",
        "LIFECYCLE_EXPECTED_ACCOUNT_ID",
        "LIFECYCLE_EXPIRY",
        "AWS_PROFILE",
        "AWS_REGION",
        "AWS_DEFAULT_REGION",
        "ECOMMERCE_LIFECYCLE_STATE_ROOT",
    ):
        env.pop(key, None)
    env["ECOMMERCE_LIFECYCLE_STATE_ROOT"] = str(state_root)
    if not keep_path:
        env["PATH"] = str(state_root.parent / "empty-bin")
    if extra:
        env.update(extra)
    return env


def run_cli(args: list[str], env: dict[str, str], timeout: int = 40) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(LIFECYCLE_PY), *args],
        cwd=str(PROJECT_ROOT),
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def read_state(state_root: Path) -> dict:
    path = state_root / "local" / "local-demo" / "lifecycle-state.json"
    return json.loads(path.read_text(encoding="utf-8"))


class LocalLifecycleTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="env-lifecycle-test-"))
        self.state_root = self.tmp / "state"
        self.env = clean_env(self.state_root)
        self.port = free_loopback_port()
        self.addCleanup(self._cleanup)

    def _cleanup(self) -> None:
        state_file = self.state_root / "local" / "local-demo" / "lifecycle-state.json"
        if state_file.is_file():
            try:
                state = json.loads(state_file.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                state = {}
            pid = state.get("pid")
            if isinstance(pid, int) and state.get("status") == "running":
                # Best-effort graceful teardown of the test-owned probe only.
                run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env, timeout=20)
                if lc.pid_alive(pid) and lc.probe_is_owned(state):
                    try:
                        os.kill(pid, 15)
                    except OSError:
                        pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _evidence_files(self) -> list[Path]:
        directory = self.state_root / "local" / "local-demo" / "evidence"
        return sorted(directory.glob("*.json")) if directory.is_dir() else []

    def test_ephemeral_full_lifecycle_and_recreate(self) -> None:
        plan = run_cli(["plan", "-e", "local-demo", "--port", str(self.port)], self.env)
        self.assertEqual(plan.returncode, 0, plan.stderr)
        self.assertIn("Start 1 loopback-only synthetic probe", plan.stdout)
        self.assertIn("Project: environment-lifecycle", plan.stdout)
        self.assertIn("Account/tenant: local only", plan.stdout)
        self.assertFalse((self.state_root / "local" / "local-demo" / "lifecycle-state.json").exists())

        status0 = run_cli(["status", "-e", "local-demo"], self.env)
        self.assertEqual(status0.returncode, 0, status0.stderr)
        self.assertIn("Status: NOT_CREATED", status0.stdout)

        bad_up = run_cli(["up", "-e", "local-demo", "--confirm", "wrong", "--port", str(self.port)], self.env)
        self.assertEqual(bad_up.returncode, 6, bad_up.stderr)
        self.assertIn("ConfirmationError", bad_up.stderr)
        self.assertFalse((self.state_root / "local" / "local-demo" / "lifecycle-state.json").exists())

        up = run_cli(["up", "-e", "local-demo", "--confirm", "local-demo", "--port", str(self.port)], self.env)
        self.assertEqual(up.returncode, 0, up.stderr)
        self.assertIn("Environment local-demo is up", up.stdout)
        for check in ("health-live", "health-ready", "api-info", "synthetic-data", "negative-404"):
            self.assertIn(f"[PASS] {check}", up.stdout)
        state = read_state(self.state_root)
        first_pid = state["pid"]
        self.assertEqual(state["status"], "running")
        self.assertEqual(state["environment"], "local-demo")
        self.assertEqual(state["persistence_profile"], "ephemeral-demo")
        self.assertTrue(lc.pid_alive(first_pid))
        self.assertTrue(state["instance_token"])

        evidence_file = self._evidence_files()[-1]
        evidence = json.loads(evidence_file.read_text(encoding="utf-8"))
        self.assertFalse(evidence["zero_cost_claimed"])
        self.assertFalse(evidence["cloud_executed"])
        self.assertEqual(evidence["action"], "started")
        self.assertEqual(evidence["status"], "healthy")
        self.assertEqual(evidence["persistence_profile"], "ephemeral-demo")
        self.assertEqual(evidence["state_file"], str((self.state_root / "local" / "local-demo" / "lifecycle-state.json").resolve()))
        self.assertEqual(len(evidence["smoke"]), 5)

        check = run_cli(["check", "-e", "local-demo"], self.env)
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("env check: PASS", check.stdout)
        self.assertIn("[PASS] local-probe", check.stdout)

        status = run_cli(["status", "-e", "local-demo"], self.env)
        self.assertEqual(status.returncode, 0, status.stderr)
        self.assertIn("Ledger status: running", status.stdout)
        self.assertIn("owned_probe_alive=True", status.stdout)
        self.assertIn("Health /health/live: HTTP 200", status.stdout)
        self.assertIn("Health /health/ready: HTTP 200", status.stdout)
        self.assertIn(f"recorded pid={first_pid}", status.stdout)

        logs = run_cli(["logs", "-e", "local-demo", "--lines", "5"], self.env)
        self.assertEqual(logs.returncode, 0, logs.stderr)
        self.assertIn("Local probe log", logs.stdout)
        self.assertIn('"component": "environment-lifecycle-probe"', logs.stdout)

        smoke = run_cli(["test", "-e", "local-demo", "--suite", "smoke"], self.env)
        self.assertEqual(smoke.returncode, 0, smoke.stderr)
        self.assertIn("[PASS] health-live", smoke.stdout)
        self.assertIn("[PASS] negative-404", smoke.stdout)

        integration = run_cli(["test", "-e", "local-demo", "--suite", "integration"], self.env)
        self.assertEqual(integration.returncode, 0, integration.stderr)
        self.assertIn("selected=contract,smoke", integration.stdout)
        self.assertIn("[PASS] contract/refuse-production", integration.stdout)
        self.assertIn("[PASS] health-ready", integration.stdout)

        res_up = run_cli(["residual-check", "-e", "local-demo"], self.env)
        self.assertEqual(res_up.returncode, 0, res_up.stderr)
        self.assertIn("probe-process | FOUND | yes", res_up.stdout)
        self.assertIn("runtime-data | FOUND | yes", res_up.stdout)
        self.assertIn("evidence | FOUND | yes", res_up.stdout)
        self.assertIn("unexpected=0", res_up.stdout)
        self.assertIn("zero provider cost is NOT claimed", res_up.stdout)

        bad_down = run_cli(["down", "-e", "local-demo", "--confirm", "nope"], self.env)
        self.assertEqual(bad_down.returncode, 6, bad_down.stderr)
        self.assertEqual(read_state(self.state_root)["status"], "running")
        self.assertTrue(lc.pid_alive(first_pid))

        evidence_before_down = set(self._evidence_files())
        down = run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(down.returncode, 0, down.stderr)
        self.assertIn("Destroy plan for local-demo", down.stdout)
        self.assertIn("Delete disposable runtime logs/data for ephemeral-demo", down.stdout)
        self.assertIn("probe-process | CLEAN | yes", down.stdout)
        self.assertIn("runtime-data | CLEAN | yes", down.stdout)
        self.assertIn("unexpected=0", down.stdout)
        state_down = read_state(self.state_root)
        self.assertEqual(state_down["status"], "down")
        self.assertIsNone(state_down["pid"])
        self.assertIsNone(state_down["last_retained_path"])
        self.assertFalse(lc.pid_alive(first_pid))
        self.assertFalse((self.state_root / "local" / "local-demo" / "runtime").exists())
        self.assertTrue((self.state_root / "local" / "local-demo" / "lifecycle-state.json").is_file())
        evidence_after_down = set(self._evidence_files())
        self.assertTrue(evidence_before_down <= evidence_after_down)
        new_evidence = sorted(evidence_after_down - evidence_before_down)
        self.assertEqual(len(new_evidence), 1)
        down_record = json.loads(new_evidence[0].read_text(encoding="utf-8"))
        self.assertEqual(down_record["action"], "down")
        self.assertFalse(down_record["cloud_executed"])
        self.assertFalse(down_record["zero_cost_claimed"])
        self.assertIsNone(down_record["retained_path"])
        self.assertEqual(down_record["residual"]["summary"]["unexpected"], 0)

        status_down = run_cli(["status", "-e", "local-demo"], self.env)
        self.assertEqual(status_down.returncode, 0, status_down.stderr)
        self.assertIn("Ledger status: down", status_down.stdout)
        self.assertIn("Health: DOWN", status_down.stdout)
        self.assertIn("Runtime directory: exists=False", status_down.stdout)

        res_down = run_cli(["residual-check", "-e", "local-demo"], self.env)
        self.assertEqual(res_down.returncode, 0, res_down.stderr)
        self.assertIn("probe-process | CLEAN | yes", res_down.stdout)
        self.assertIn("runtime-data | CLEAN | yes", res_down.stdout)
        self.assertIn("unexpected=0", res_down.stdout)

        # Recreate from the committed IaC/policy with all prior evidence preserved.
        up_again = run_cli(["up", "-e", "local-demo", "--confirm", "local-demo", "--port", str(self.port)], self.env)
        self.assertEqual(up_again.returncode, 0, up_again.stderr)
        state2 = read_state(self.state_root)
        self.assertEqual(state2["status"], "running")
        self.assertNotEqual(state2["pid"], first_pid)
        self.assertTrue(lc.pid_alive(state2["pid"]))
        self.assertTrue(evidence_before_down <= set(self._evidence_files()))

        noop_up = run_cli(["up", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(noop_up.returncode, 0, noop_up.stderr)
        self.assertIn("Probe already running", noop_up.stdout)
        self.assertEqual(read_state(self.state_root)["pid"], state2["pid"])
        last_up = json.loads(self._evidence_files()[-1].read_text(encoding="utf-8"))
        self.assertEqual(last_up["action"], "already-running")

        down2 = run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(down2.returncode, 0, down2.stderr)
        self.assertFalse(lc.pid_alive(state2["pid"]))
        self.assertEqual(read_state(self.state_root)["status"], "down")
        self.assertGreaterEqual(len(self._evidence_files()), 9)

    def test_retain_demo_data_persistence_and_second_recreate(self) -> None:
        port = self.port
        up = run_cli(
            ["up", "-e", "local-demo", "--persistence", "retain-demo-data",
             "--confirm", "local-demo", "--port", str(port)],
            self.env,
        )
        self.assertEqual(up.returncode, 0, up.stderr)
        self.assertIn("Persistence profile: retain-demo-data", up.stdout)
        state = read_state(self.state_root)
        data_dir = Path(state["data_dir"])
        self.assertTrue((data_dir / "probe-state.json").is_file())
        (data_dir / "synthetic-note.txt").write_text("retained run one\n", encoding="utf-8")

        down = run_cli(
            ["down", "-e", "local-demo", "--persistence", "retain-demo-data",
             "--confirm", "local-demo"],
            self.env,
        )
        self.assertEqual(down.returncode, 0, down.stderr)
        self.assertIn("Preserve synthetic data by moving it", down.stdout)
        self.assertIn("retained-data | FOUND | yes", down.stdout)
        state_down = read_state(self.state_root)
        self.assertEqual(state_down["status"], "down")
        retained_root = self.state_root / "local" / "local-demo" / "retained-data"
        snapshots = sorted(retained_root.iterdir())
        self.assertEqual(len(snapshots), 1)
        self.assertEqual((snapshots[0] / "synthetic-note.txt").read_text(encoding="utf-8"), "retained run one\n")
        self.assertTrue((snapshots[0] / "probe-state.json").is_file())
        self.assertFalse((self.state_root / "local" / "local-demo" / "runtime").exists())
        self.assertEqual(Path(state_down["last_retained_path"]).resolve(), snapshots[0].resolve())

        res = run_cli(["residual-check", "-e", "local-demo", "--persistence", "retain-demo-data"], self.env)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("retained-data | FOUND | yes", res.stdout)
        self.assertIn("unexpected=0", res.stdout)

        up2 = run_cli(
            ["up", "-e", "local-demo", "--persistence", "retain-demo-data",
             "--confirm", "local-demo", "--port", str(port)],
            self.env,
        )
        self.assertEqual(up2.returncode, 0, up2.stderr)
        state2 = read_state(self.state_root)
        data_dir2 = Path(state2["data_dir"])
        self.assertTrue((data_dir2 / "probe-state.json").is_file())
        self.assertFalse((data_dir2 / "synthetic-note.txt").exists())
        (data_dir2 / "synthetic-note.txt").write_text("retained run two\n", encoding="utf-8")

        down2 = run_cli(
            ["down", "-e", "local-demo", "--persistence", "retain-demo-data",
             "--confirm", "local-demo"],
            self.env,
        )
        self.assertEqual(down2.returncode, 0, down2.stderr)
        snapshots2 = sorted(retained_root.iterdir())
        self.assertEqual(len(snapshots2), 2)
        notes = sorted((path / "synthetic-note.txt").read_text(encoding="utf-8") for path in snapshots2)
        self.assertEqual(notes, ["retained run one\n", "retained run two\n"])
        state_down2 = read_state(self.state_root)
        self.assertEqual(state_down2["status"], "down")

    def test_corrupt_state_fails_closed_and_residual_reports_unknown(self) -> None:
        ledger_dir = self.state_root / "local" / "local-demo"
        ledger_dir.mkdir(parents=True, exist_ok=True)
        (ledger_dir / "lifecycle-state.json").write_text("{not-json", encoding="utf-8")
        for command in (["status", "-e", "local-demo"], ["down", "-e", "local-demo", "--confirm", "local-demo"]):
            result = run_cli(command, self.env)
            self.assertEqual(result.returncode, 5, result.stderr)
        still_corrupt = (ledger_dir / "lifecycle-state.json").read_text(encoding="utf-8")
        self.assertEqual(still_corrupt, "{not-json")

        res = run_cli(["residual-check", "-e", "local-demo"], self.env)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("state-ledger | UNKNOWN | no", res.stdout)
        self.assertIn("unexpected=1", res.stdout)

    def test_unverified_live_pid_is_never_signalled_by_down(self) -> None:
        ledger_dir = self.state_root / "local" / "local-demo"
        ledger_dir.mkdir(parents=True, exist_ok=True)
        decoy = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(60)"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.addCleanup(lambda: decoy.poll() is None and decoy.kill())
        stale = {
            "schema_version": 1,
            "environment": "local-demo",
            "status": "running",
            "pid": decoy.pid,
            "port": self.port,
            "host": "127.0.0.1",
            "instance_token": "not-this-process-token",
            "persistence_profile": "ephemeral-demo",
        }
        (ledger_dir / "lifecycle-state.json").write_text(json.dumps(stale), encoding="utf-8")
        down = run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(down.returncode, 5, down.stderr)
        self.assertIn("refusing to signal", down.stderr)
        self.assertIsNone(decoy.poll(), "unrelated live pid must remain alive")
        self.assertEqual(json.loads((ledger_dir / "lifecycle-state.json").read_text(encoding="utf-8"))["pid"], decoy.pid)

    def test_stale_running_state_requires_down_before_up(self) -> None:
        ledger_dir = self.state_root / "local" / "local-demo"
        ledger_dir.mkdir(parents=True, exist_ok=True)
        stale = {
            "schema_version": 1,
            "environment": "local-demo",
            "status": "running",
            "pid": 999999,
            "port": self.port,
            "host": "127.0.0.1",
            "instance_token": "deadbeef",
            "persistence_profile": "ephemeral-demo",
        }
        (ledger_dir / "lifecycle-state.json").write_text(json.dumps(stale), encoding="utf-8")
        check = run_cli(["check", "-e", "local-demo"], self.env)
        self.assertEqual(check.returncode, 5, check.stderr)
        up = run_cli(["up", "-e", "local-demo", "--confirm", "local-demo", "--port", str(self.port)], self.env)
        self.assertEqual(up.returncode, 5, up.stderr)
        self.assertIn("not verified", up.stderr)
        down = run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(down.returncode, 0, down.stderr)
        up2 = run_cli(["up", "-e", "local-demo", "--confirm", "local-demo", "--port", str(self.port)], self.env)
        self.assertEqual(up2.returncode, 0, up2.stderr)
        down2 = run_cli(["down", "-e", "local-demo", "--confirm", "local-demo"], self.env)
        self.assertEqual(down2.returncode, 0, down2.stderr)


class RefusalAndGuardTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="env-lifecycle-guard-"))
        self.state_root = self.tmp / "state"
        self.env = clean_env(self.state_root)
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_refused_environment_names(self) -> None:
        for name in ("prod", "production", "shared", "platform", "default", "unknown", "dev", "team-prod-demo", "shared-lab"):
            result = run_cli(["plan", "-e", name], self.env)
            self.assertEqual(result.returncode, 3, f"{name}: {result.stderr}")
            self.assertIn("RefusalError", result.stderr)
        self.assertFalse(self.state_root.exists())

    def test_refused_profiles_regions_expiry_and_unsafe_state_roots(self) -> None:
        prod = run_cli(["plan", "-e", "aws-dev", "--persistence", "production"], self.env)
        self.assertEqual(prod.returncode, 3, prod.stderr)
        retain_cloud = run_cli(["plan", "-e", "aws-dev", "--persistence", "retain-demo-data"], self.env)
        self.assertEqual(retain_cloud.returncode, 3, retain_cloud.stderr)
        bad_region = run_cli(["plan", "-e", "aws-dev", "--cloud-read", "--region", "not-a-region"], self.env)
        self.assertEqual(bad_region.returncode, 2, bad_region.stderr)
        bad_expiry = run_cli(["plan", "-e", "aws-dev", "--cloud-read", "--expiry", "2099/01/01"], self.env)
        self.assertEqual(bad_expiry.returncode, 2, bad_expiry.stderr)
        workspace_root = PROJECT_ROOT.parent.parent
        sneaky = [
            str(workspace_root / "05_INFRASTRUCTURE" / "terraform" / "evil-state"),
            str(workspace_root / "04_APPLICATION" / "ecommerce-platform" / "state"),
            str(workspace_root / "06_OPERATIONS" / "ENVIRONMENT_LIFECYCLE.md" / "state"),
            str(workspace_root),
        ]
        for root in sneaky:
            result = run_cli(["--state-root", root, "plan", "-e", "local-demo"], self.env)
            self.assertEqual(result.returncode, 3, f"{root}: {result.stderr}")
            self.assertIn("RefusalError", result.stderr)
            self.assertFalse(Path(root).exists() and root.endswith("evil-state"))

    def test_cloud_commands_fail_closed_without_guards(self) -> None:
        commands = [
            ["check", "-e", "aws-dev"],
            ["plan", "-e", "aws-dev"],
            ["up", "-e", "aws-dev", "--confirm", "aws-dev"],
            ["status", "-e", "aws-dev"],
            ["logs", "-e", "aws-dev"],
            ["test", "-e", "aws-dev", "--suite", "smoke"],
            ["down", "-e", "aws-dev", "--confirm", "aws-dev"],
            ["residual-check", "-e", "aws-dev"],
        ]
        for args in commands:
            result = run_cli(args, self.env)
            self.assertEqual(result.returncode, 4, f"{args}: {result.stderr}")
            self.assertIn("GuardError", result.stderr)
            self.assertIn("blocked before any AWS call", result.stderr + result.stdout)
        self.assertFalse(self.state_root.exists())

    def test_cloud_preflight_fails_without_tools_and_never_creates_state(self) -> None:
        future = (date.today() + timedelta(days=30)).isoformat()
        empty_env = clean_env(
            self.state_root,
            extra={
                "ALLOW_CLOUD_READ": "1",
                "ALLOW_CLOUD_LIFECYCLE": "1",
                "LIFECYCLE_EXPECTED_ACCOUNT_ID": "123456789012",
                "LIFECYCLE_EXPIRY": future,
                "AWS_PROFILE": "approved-lab-profile",
            },
            keep_path=False,
        )
        commands = [
            ["check", "-e", "aws-dev"],
            ["plan", "-e", "aws-dev"],
            ["up", "-e", "aws-dev", "--confirm", "aws-dev"],
            ["status", "-e", "aws-dev"],
            ["logs", "-e", "aws-dev"],
            ["test", "-e", "aws-dev", "--suite", "smoke"],
            ["down", "-e", "aws-dev", "--confirm", "aws-dev"],
            ["residual-check", "-e", "aws-dev"],
        ]
        for args in commands:
            result = run_cli(args, empty_env)
            self.assertEqual(result.returncode, 5, f"{args}: {result.stdout}\n{result.stderr}")
            combined = result.stdout + result.stderr
            if args[0] == "check":
                self.assertIn("env check: FAIL", result.stdout)
                self.assertIn("[FAIL] aws-cli-v2", result.stdout)
                self.assertIn("[FAIL] terraform-cli", result.stdout)
                self.assertIn("skipped: need approved", result.stdout)
            else:
                self.assertIn("preflight failed", combined)
                self.assertIn("no mutation", combined)
        self.assertFalse(self.state_root.exists())

    def test_cloud_contract_suite_is_local_evidence_only(self) -> None:
        result = run_cli(["test", "-e", "aws-dev", "--suite", "contract"], self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[PASS] contract/residual-commands-readonly", result.stdout)
        self.assertIn("[PASS] contract/cloud-profile-allowlist", result.stdout)
        evidence_dir = self.state_root / "aws-dev" / "evidence"
        files = sorted(evidence_dir.glob("test-*.json"))
        self.assertEqual(len(files), 1)
        record = json.loads(files[0].read_text(encoding="utf-8"))
        self.assertFalse(record["cloud_read_executed"])
        self.assertFalse(record["cloud_mutation_executed"])
        self.assertFalse(record["zero_cost_claimed"])
        self.assertEqual(record["environment"], "aws-dev")

    def test_help_and_wrappers(self) -> None:
        empty_env = clean_env(self.state_root, keep_path=False)
        result = run_cli(["--help"], empty_env)
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ("check", "plan", "up", "status", "logs", "test", "down", "residual-check"):
            self.assertIn(command, result.stdout)
        version = run_cli(["--version"], empty_env)
        self.assertEqual(version.returncode, 0)
        self.assertIn("env-lifecycle 1.0.0", version.stdout)
        self.assertTrue(ENV_WRAPPER.is_file())
        wrapper_mode = ENV_WRAPPER.stat().st_mode
        self.assertTrue(bool(wrapper_mode & stat.S_IXUSR))
        self.assertIn("lifecycle.py", ENV_WRAPPER.read_text(encoding="utf-8"))
        self.assertIn("lifecycle.py", (PROJECT_ROOT / "bin" / "env.cmd").read_text(encoding="utf-8"))
        self.assertIn("lifecycle.py", (PROJECT_ROOT / "bin" / "env.ps1").read_text(encoding="utf-8"))
        gitignore = GITIGNORE.read_text(encoding="utf-8")
        self.assertIn(".lifecycle/", gitignore)


class PureFunctionTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = lc.load_policy()
        self.tmp = Path(tempfile.mkdtemp(prefix="env-lifecycle-pure-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_policy_shape_and_validation_errors(self) -> None:
        self.assertEqual(self.policy["schema_version"], 1)
        self.assertEqual(set(self.policy["allowed_environments"]), {"local-demo", "aws-dev"})
        self.assertEqual(self.policy["cloud"]["allowed_profiles"], ["ephemeral-demo"])
        self.assertFalse(self.policy["persistence_profiles"]["production"]["allowed"])
        self.assertTrue(self.policy["persistence_profiles"]["retain-demo-data"].get("local_only"))
        self.assertEqual(len(self.policy["residual_categories"]), 18)
        self.assertEqual(self.policy["cloud"]["billing_lag_hours"], 24)
        self.assertFalse(self.policy["local"]["host"] != "127.0.0.1")
        broken = copy.deepcopy(self.policy)
        del broken["cloud"]
        with self.assertRaises(lc.RefusalError):
            lc.validate_policy(broken)
        broken = copy.deepcopy(self.policy)
        broken["residual_categories"].append(dict(broken["residual_categories"][0]))
        with self.assertRaises(lc.RefusalError):
            lc.validate_policy(broken)
        broken = copy.deepcopy(self.policy)
        broken["residual_categories"][0]["commands"] = "aws ec2 run-instances"
        with self.assertRaises(lc.RefusalError):
            lc.validate_policy(broken)

    def test_environment_and_date_validation(self) -> None:
        self.assertEqual(lc.resolve_environment_name(self.policy, "local-demo"), "local-demo")
        self.assertEqual(lc.resolve_environment_name(self.policy, " aws-dev "), "aws-dev")
        for raw in ("prod", "production", "shared", "platform", "default", "unknown", "x-prod", "shared-a", "", "Bad_Name", "../x", "a" * 40):
            with self.assertRaises(lc.RefusalError, msg=raw):
                lc.resolve_environment_name(self.policy, raw)
        self.assertEqual(lc.validate_iso_date("2099-12-31"), date(2099, 12, 31))
        self.assertEqual(lc.validate_iso_date("2028-02-29"), date(2028, 2, 29))
        for raw in ("2027-02-29", "2099/01/01", "99-01-01", "2099-1-1"):
            with self.assertRaises(lc.UsageError, msg=raw):
                lc.validate_iso_date(raw)

    def test_state_root_resolution_guards(self) -> None:
        default_root = (PROJECT_ROOT / ".lifecycle").resolve()
        with mock.patch.dict(os.environ, {}, clear=True):
            self.assertEqual(lc.resolve_state_root(None, self.policy), default_root)
        self.assertEqual(
            lc.resolve_state_root(str(PROJECT_ROOT / ".lifecycle" / "nested"), self.policy),
            (PROJECT_ROOT / ".lifecycle" / "nested").resolve(),
        )
        workspace_root = lc.WORKSPACE_ROOT.resolve()
        for bad in (
            workspace_root,
            lc.WORKSPACE_ROOT / "04_APPLICATION" / "ecommerce-platform",
            lc.WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform" / "x",
            lc.WORKSPACE_ROOT / "06_OPERATIONS" / "ENVIRONMENT_LIFECYCLE.md" / "x",
            Path.home().resolve(),
        ):
            with self.assertRaises(lc.RefusalError, msg=str(bad)):
                lc.resolve_state_root(str(bad), self.policy)

    def test_state_paths_and_safe_removal(self) -> None:
        root = self.tmp / "state"
        self.assertEqual(lc.safe_state_path(root, "local/demo/ledger.json"), (root / "local/demo/ledger.json").resolve())
        for bad in ("../escape", "/abs/path", "", "a/../../b"):
            with self.assertRaises(lc.RefusalError, msg=bad):
                lc.safe_state_path(root, bad)
        inside = root / "inside" / "dir"
        inside.mkdir(parents=True)
        outside = self.tmp / "outside.txt"
        outside.write_text("keep", encoding="utf-8")
        with self.assertRaises(lc.RefusalError):
            lc.remove_tree_safe(outside, root)
        with self.assertRaises(lc.RefusalError):
            lc.remove_tree_safe(root, root)
        self.assertTrue(outside.is_file())
        lc.remove_tree_safe(inside, root)
        self.assertFalse(inside.exists())
        self.assertTrue(root.exists())
        link = root / "link"
        link.symlink_to(outside)
        lc.remove_tree_safe(link, root)
        self.assertFalse(link.exists())
        self.assertTrue(outside.is_file())

    def test_build_context_local_and_cloud(self) -> None:
        local_args = argparse.Namespace(
            environment="local-demo", persistence=None, region="eu-west-1",
            aws_profile="ignored", expiry="1999-01-01", expected_account=None,
        )
        local_ctx = lc.build_context(self.policy, self.tmp / "s1", local_args)
        self.assertEqual(local_ctx.target, "local")
        self.assertEqual(local_ctx.region, "local")
        self.assertEqual(local_ctx.persistence, "ephemeral-demo")
        self.assertEqual(local_ctx.state_key, "local/local-demo/lifecycle-state.json")
        self.assertEqual(local_ctx.ledger_key, "local/local-demo/lifecycle-state.json")
        self.assertEqual(local_ctx.tags["env"], "local-demo")
        self.assertEqual(local_ctx.tags["expiry"], "disposable")
        self.assertIsNone(local_ctx.terraform_dir)
        self.assertEqual(len(local_ctx.protected_paths), 4)

        cloud_args = argparse.Namespace(
            environment="aws-dev", persistence=None, region="us-west-2",
            aws_profile="approved-lab", expiry="2099-06-30", expected_account="123456789012",
        )
        cloud_ctx = lc.build_context(self.policy, self.tmp / "s2", cloud_args)
        self.assertEqual(cloud_ctx.target, "cloud")
        self.assertEqual(cloud_ctx.region, "us-west-2")
        self.assertEqual(cloud_ctx.workspace, "aws-dev")
        self.assertEqual(cloud_ctx.tags["expiry"], "2099-06-30")
        self.assertEqual(cloud_ctx.aws_profile, "approved-lab")
        self.assertTrue(str(cloud_ctx.terraform_dir).endswith("05_INFRASTRUCTURE/terraform/environments/aws-dev"))
        self.assertTrue(str(cloud_ctx.backend_hcl).endswith("backend.hcl"))
        self.assertTrue(str(cloud_ctx.backend_example).endswith("backend.hcl.example"))
        self.assertEqual(cloud_ctx.state_key, "env/aws-dev/terraform.tfstate")

        bad_region = argparse.Namespace(environment="aws-dev", persistence=None, region="bad", aws_profile="p", expiry="2099-01-01")
        with self.assertRaises(lc.UsageError):
            lc.build_context(self.policy, self.tmp / "s3", bad_region)
        bad_expiry = argparse.Namespace(environment="aws-dev", persistence=None, region="us-east-1", aws_profile="p", expiry="3000-99-99")
        with self.assertRaises(lc.UsageError):
            lc.build_context(self.policy, self.tmp / "s3", bad_expiry)
        prod = argparse.Namespace(environment="aws-dev", persistence="production", region="us-east-1", aws_profile="p", expiry="2099-01-01")
        with self.assertRaises(lc.RefusalError):
            lc.build_context(self.policy, self.tmp / "s3", prod)
        retain = argparse.Namespace(environment="aws-dev", persistence="retain-demo-data", region="us-east-1", aws_profile="p", expiry="2099-01-01")
        with self.assertRaises(lc.RefusalError):
            lc.build_context(self.policy, self.tmp / "s3", retain)

    def test_terraform_env_propagates_profile_and_region(self) -> None:
        cloud_args = argparse.Namespace(
            environment="aws-dev", persistence=None, region="us-east-2",
            aws_profile="approved-lab", expiry="2099-06-30",
        )
        ctx = lc.build_context(self.policy, self.tmp / "s", cloud_args)
        with mock.patch.dict(os.environ, {"AWS_PROFILE": "wrong", "AWS_REGION": "wrong"}, clear=False):
            env = lc.terraform_env(ctx)
        self.assertEqual(env["AWS_PROFILE"], "approved-lab")
        self.assertEqual(env["AWS_REGION"], "us-east-2")
        self.assertEqual(env["AWS_DEFAULT_REGION"], "us-east-2")
        self.assertEqual(env["TF_INPUT"], "0")
        self.assertEqual(env["AWS_EC2_METADATA_DISABLED"], "true")

    def test_typed_confirmation(self) -> None:
        args = argparse.Namespace(environment="local-demo", persistence=None)
        ctx = lc.build_context(self.policy, self.tmp / "s", args)
        with self.assertRaises(lc.ConfirmationError):
            lc.require_typed_confirmation(ctx, "wrong", "down")
        lc.require_typed_confirmation(ctx, "local-demo", "down")
        with mock.patch.object(sys, "stdin", io.StringIO()):
            with self.assertRaises(lc.ConfirmationError):
                lc.require_typed_confirmation(ctx, None, "down")
        with mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)):
            with mock.patch("builtins.input", return_value="local-demo"):
                lc.require_typed_confirmation(ctx, None, "down")
        with mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)):
            with mock.patch("builtins.input", return_value="nope"):
                with self.assertRaises(lc.ConfirmationError):
                    lc.require_typed_confirmation(ctx, None, "down")

    def test_cloud_guards(self) -> None:
        args = argparse.Namespace(
            environment="aws-dev", persistence=None, region="us-east-1",
            aws_profile="approved-lab", expiry="2099-06-30",
        )
        ctx = lc.build_context(self.policy, self.tmp / "s", args)
        bare = argparse.Namespace(cloud_read=False)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ALLOW_CLOUD_READ", None)
            os.environ.pop("ALLOW_CLOUD_LIFECYCLE", None)
            with self.assertRaises(lc.GuardError):
                lc.require_cloud_write(ctx)
            with self.assertRaises(lc.GuardError):
                lc.require_cloud_read(ctx, bare)
            lc.require_cloud_read(ctx, argparse.Namespace(cloud_read=True))
            os.environ["ALLOW_CLOUD_READ"] = "1"
            lc.require_cloud_read(ctx, bare)
            with self.assertRaises(lc.GuardError):
                lc.require_cloud_write(ctx)
            os.environ["ALLOW_CLOUD_LIFECYCLE"] = "1"
            lc.require_cloud_write(ctx)
            lc.require_cloud_read(ctx, bare, write_implies_read=True)

    def test_policy_commands_are_read_only(self) -> None:
        total = 0
        for category in self.policy["residual_categories"]:
            for command in category["commands"]:
                total += 1
                tokens = lc.shlex.split(command)
                self.assertIsNone(lc.forbidden_policy_command(tokens), command)
                self.assertIn("--region", tokens)
                self.assertIn("--output", tokens)
        self.assertEqual(total, 30)
        bad_commands = [
            [],
            ["aws"],
            ["terraform", "apply"],
            ["aws", "ec2", "terminate-instances"],
            ["aws", "ec2", "run-instances"],
            ["aws", "iam", "create-access-key"],
            ["aws", "s3", "rm", "s3://bucket/key", "--recursive"],
            ["aws", "s3api", "delete-bucket"],
            ["aws", "ecs", "update-service"],
            ["aws", "rds", "delete-db-instance"],
            ["aws", "dynamodb", "delete-item"],
            ["aws", "kms", "schedule-key-deletion"],
            ["aws", "secretsmanager", "delete-secret"],
            ["aws", "apigatewayv2", "delete-api"],
            ["aws", "logs", "delete-log-group"],
        ]
        for tokens in bad_commands:
            self.assertIsNotNone(lc.forbidden_policy_command(tokens), tokens)

    def test_parse_backend_result_count_plan_and_summary_helpers(self) -> None:
        example = PROJECT_ROOT.parent.parent / "05_INFRASTRUCTURE" / "terraform" / "environments" / "aws-dev" / "backend.hcl.example"
        parsed = lc.parse_backend_hcl(example)
        self.assertEqual(parsed["key"], "env/aws-dev/terraform.tfstate")
        self.assertEqual(parsed["region"], "us-east-1")
        self.assertEqual(parsed["use_lockfile"], "true")
        self.assertEqual(lc.result_count(None), 0)
        self.assertEqual(lc.result_count([]), 0)
        self.assertEqual(lc.result_count({}), 0)
        self.assertEqual(lc.result_count([1, 2, 3]), 3)
        self.assertEqual(lc.result_count({"ResourceTagMappingList": [{}, {}]}), 2)
        self.assertEqual(lc.result_count({"Aliases": [1]}), 1)
        self.assertEqual(lc.result_count({"unknown": [1, 2, 3, 4]}), 4)
        self.assertEqual(lc.result_count({"a": "scalar"}), 0)
        self.assertEqual(lc.result_count(5), 1)
        plan_text = "\n".join([
            "Terraform will perform the following actions:",
            "  # module.a.aws_ecs_service.x will be destroyed",
            '  - resource "aws_ecs_service" "x" {}',
            "  # module.b.aws_s3_bucket.y will be created",
            "  # module.c.aws_iam_role.z will be updated in-place",
            "Plan: 1 to add, 1 to change, 1 to destroy.",
        ])
        summary = lc.plan_summary(plan_text)
        self.assertEqual(summary["line_count"], 6)
        self.assertEqual(summary["resource_actions"], 3)
        self.assertEqual(len(summary["plan_tail"]), 6)
        self.assertEqual(len(summary["sha256"]), 64)
        rows = [
            {"status": "FOUND", "expected": False},
            {"status": "FOUND", "expected": True},
            {"status": "CLEAN", "expected": True},
            {"status": "UNKNOWN", "expected": False},
            {"status": "MANUAL_REVIEW", "expected": False},
        ]
        stats = lc.summarize_rows(rows)
        self.assertEqual(stats, {"found": 2, "clean": 1, "unknown": 1, "manual_review": 1, "unexpected": 2})
        self.assertTrue(lc.checks_ok([{"passed": True}, {"passed": None}]))
        self.assertFalse(lc.checks_ok([{"passed": True}, {"passed": False}]))


class CloudOrchestrationMockedTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="env-lifecycle-cloud-mock-"))
        self.policy = lc.load_policy()
        self.cloud_args = argparse.Namespace(
            environment="aws-dev", persistence=None, region="us-east-1",
            aws_profile="approved-lab", expiry="2099-06-30", expected_account="123456789012",
            confirm=None, cloud_read=True, no_save=False, suite="smoke",
            lines=10, service="all", since_minutes=15, port=None,
        )
        self.ctx = lc.build_context(self.policy, self.tmp / "state", self.cloud_args)
        self.live = {
            "account": "123456789012", "arn": "arn:aws:iam::123456789012:role/course-lab-role",
            "user_id": "AIDAEXAMPLE", "profile": "approved-lab", "region": "us-east-1",
        }
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_cloud_up_requires_confirmation_after_plan_then_saves_full_evidence(self) -> None:
        calls: list[str] = []
        show_text = (
            "Terraform will perform the following actions:\n"
            "  # module.runtime.aws_ecs_service.catalog will be created\n"
            "  # module.edge.aws_apigatewayv2_api.main will be created\n"
            "Plan: 2 to add, 0 to change, 0 to destroy.\n"
        )

        def fake_plan(ctx: lc.EnvContext, destroy: bool = False, out_file: Path | None = None) -> subprocess.CompletedProcess[str]:
            calls.append(f"plan:destroy={destroy}")
            if out_file is None:
                return subprocess.CompletedProcess([], 0, show_text, "")
            out_file.write_bytes(b"fake-plan-binary")
            return subprocess.CompletedProcess([], 0, "", "")

        def fake_show(ctx: lc.EnvContext, plan_file: Path) -> str:
            calls.append("show")
            return show_text

        def fake_apply(ctx: lc.EnvContext, plan_file: Path) -> subprocess.CompletedProcess[str]:
            calls.append("apply")
            return subprocess.CompletedProcess([], 0, "Apply complete! Resources: 2 added.\n", "")

        def fake_outputs(ctx: lc.EnvContext) -> dict:
            calls.append("outputs")
            return {
                "runtime_enabled": True, "runtime_service_count": 8, "target_group_count": 9,
                "internal_alb_enabled": True, "public_alb_enabled": True, "edge_enabled": True,
                "observability_alarm_count": 12, "observability_dashboard_name": "tf-aws-dev",
                "edge_api_invoke_url": "https://example.invalid",
            }

        def fake_smoke(ctx: lc.EnvContext, profile: str, outputs: dict) -> list[dict]:
            calls.append("smoke")
            return [{"name": "edge-health", "url": "https://example.invalid/health", "status": 200,
                     "passed": True, "detail": "mocked 200"}]

        with mock.patch.object(lc, "ensure_cloud_preflight", return_value=self.live), \
                mock.patch.object(lc, "terraform_init", side_effect=lambda ctx: calls.append("init")), \
                mock.patch.object(lc, "terraform_plan", side_effect=fake_plan), \
                mock.patch.object(lc, "terraform_show_plan", side_effect=fake_show), \
                mock.patch.object(lc, "terraform_apply_plan", side_effect=fake_apply), \
                mock.patch.object(lc, "terraform_outputs", side_effect=fake_outputs), \
                mock.patch.object(lc, "cloud_smoke", side_effect=fake_smoke), \
                mock.patch.object(sys, "stdin", io.StringIO()):
            with self.assertRaises(lc.ConfirmationError):
                lc.cmd_up(self.ctx, self.cloud_args)
            self.assertEqual(calls, ["init", "plan:destroy=False", "show"])
            self.assertFalse(list(self.ctx.evidence_dir.glob("up-*.json")) if self.ctx.evidence_dir.is_dir() else [])
            self.assertFalse(list(self.ctx.plans_dir.glob("*.tfplan")) if self.ctx.plans_dir.is_dir() else [])

            calls.clear()
            self.cloud_args.confirm = "aws-dev"
            rc = lc.cmd_up(self.ctx, self.cloud_args)
            self.assertEqual(rc, 0)
            self.assertEqual(calls, ["init", "plan:destroy=False", "show", "apply", "outputs", "smoke"])
            self.assertFalse(list(self.ctx.plans_dir.glob("*.tfplan")))
            files = sorted(self.ctx.evidence_dir.glob("up-*.json"))
            self.assertEqual(len(files), 1)
            record = json.loads(files[0].read_text(encoding="utf-8"))
            self.assertEqual(record["action"], "apply-succeeded")
            self.assertTrue(record["cloud_mutation_attempted"])
            self.assertFalse(record["zero_cost_claimed"])
            self.assertEqual(record["status"], "applied-smoke-passed")
            self.assertEqual(record["account_last4"], "9012")
            self.assertEqual(record["apply_output"], "Apply complete! Resources: 2 added.\n")
            self.assertEqual(len(record["apply_output_sha256"]), 64)
            self.assertEqual(record["plan"]["resource_actions"], 2)
            self.assertEqual(record["selected_outputs"]["edge_enabled"], True)

    def test_cloud_plan_preview_is_read_only(self) -> None:
        plan_text = "Terraform will perform the following actions:\n  # aws_s3_bucket.x will be created\nPlan: 1 to add, 0 to change, 0 to destroy.\n"
        with mock.patch.object(lc, "ensure_cloud_preflight", return_value=self.live), \
                mock.patch.object(lc, "terraform_init") as init_mock, \
                mock.patch.object(lc, "terraform_plan", return_value=subprocess.CompletedProcess([], 0, plan_text, "")) as plan_mock, \
                mock.patch.object(lc, "terraform_apply_plan") as apply_mock:
            rc = lc.cmd_plan(self.ctx, self.cloud_args)
            self.assertEqual(rc, 0)
            init_mock.assert_called_once()
            plan_mock.assert_called_once()
            apply_mock.assert_not_called()
            self.assertIsNone(plan_mock.call_args.kwargs["out_file"])
            files = sorted(self.ctx.evidence_dir.glob("plan-*.json"))
            self.assertEqual(len(files), 1)
            record = json.loads(files[0].read_text(encoding="utf-8"))
            self.assertEqual(record["action"], "plan-preview")
            self.assertTrue(record["cloud_read_executed"])
            self.assertFalse(record["cloud_mutation_executed"])
            self.assertFalse(record["zero_cost_claimed"])
            self.assertIn("not available", record["cost_estimate"])

    def test_cloud_down_requires_confirmation_then_captures_output_and_inventory(self) -> None:
        calls: list[str] = []
        show_text = (
            "Terraform will perform the following actions:\n"
            "  # module.ecs.aws_ecs_service.catalog will be destroyed\n"
            "Plan: 0 to add, 0 to change, 1 to destroy.\n"
        )
        residual = {
            "rows": [
                {"id": "ecs", "status": "CLEAN", "expected": False, "detail": "0", "owner": "course-platform",
                 "billing": "Fargate hours", "manual_action": "confirm"},
                {"id": "s3", "status": "FOUND", "expected": False, "detail": "1 bucket", "owner": "course-platform",
                 "billing": "stored bytes", "manual_action": "review versions and delete"},
                {"id": "confluent-cloud", "status": "MANUAL_REVIEW", "expected": False, "detail": "manual", "owner": "learner",
                 "billing": "cluster hours", "manual_action": "console check"},
                {"id": "state-backend", "status": "FOUND", "expected": True, "detail": "preserved", "owner": "platform",
                 "billing": "small ongoing state storage", "manual_action": "keep"},
                {"id": "protected-source", "status": "CLEAN", "expected": True, "detail": "present", "owner": "maintainer",
                 "billing": "none", "manual_action": "keep"},
            ],
        }
        residual["summary"] = lc.summarize_rows(residual["rows"])
        residual.update({
            "environment": "aws-dev", "target": "cloud", "region": "us-east-1",
            "account_last4": "9012", "profile_last4": "role", "cloud_executed": True,
            "billing_lag_hours": 24,
            "settlement_note": self.policy["cloud"]["settlement_note"],
            "zero_cost_claimed": False,
        })

        def fake_plan(ctx: lc.EnvContext, destroy: bool = False, out_file: Path | None = None) -> subprocess.CompletedProcess[str]:
            calls.append(f"plan:destroy={destroy}")
            assert out_file is not None
            out_file.write_bytes(b"fake-destroy-plan")
            return subprocess.CompletedProcess([], 0, "", "")

        def fake_apply(ctx: lc.EnvContext, plan_file: Path) -> subprocess.CompletedProcess[str]:
            calls.append("apply")
            return subprocess.CompletedProcess([], 0, "Destroy complete! Resources: 1 destroyed.\n", "")

        def fake_residual(ctx: lc.EnvContext, profile: str, live: dict) -> dict:
            calls.append("residual")
            return residual

        with mock.patch.object(lc, "ensure_cloud_preflight", return_value=self.live), \
                mock.patch.object(lc, "terraform_init", side_effect=lambda ctx: calls.append("init")), \
                mock.patch.object(lc, "terraform_plan", side_effect=fake_plan), \
                mock.patch.object(lc, "terraform_show_plan", side_effect=lambda ctx, plan: (calls.append("show"), show_text)[1]), \
                mock.patch.object(lc, "terraform_apply_plan", side_effect=fake_apply), \
                mock.patch.object(lc, "collect_cloud_residual", side_effect=fake_residual), \
                mock.patch.object(sys, "stdin", io.StringIO()):
            with self.assertRaises(lc.ConfirmationError):
                lc.cmd_down(self.ctx, self.cloud_args)
            self.assertEqual(calls, ["init", "plan:destroy=True", "show"])
            self.assertFalse(list(self.ctx.plans_dir.glob("*.tfplan")))

            calls.clear()
            self.cloud_args.confirm = "aws-dev"
            rc = lc.cmd_down(self.ctx, self.cloud_args)
            self.assertEqual(rc, 0)
            self.assertEqual(calls, ["init", "plan:destroy=True", "show", "apply", "residual"])
            files = sorted(self.ctx.evidence_dir.glob("down-*.json"))
            self.assertEqual(len(files), 1)
            record = json.loads(files[0].read_text(encoding="utf-8"))
            self.assertEqual(record["action"], "destroy-plan-applied")
            self.assertEqual(record["destroy_output"], "Destroy complete! Resources: 1 destroyed.\n")
            self.assertEqual(len(record["destroy_output_sha256"]), 64)
            self.assertTrue(record["state_backend_preserved"])
            self.assertTrue(record["delete_disposable_data"])
            self.assertFalse(record["zero_cost_claimed"])
            self.assertEqual(record["status"], "destroy-applied-residual-review-required")
            self.assertEqual(record["residual"]["summary"]["unexpected"], 1)
            self.assertEqual(record["residual"]["summary"]["manual_review"], 1)

    def test_cloud_smoke_skips_safely_and_checks_health_with_mocks(self) -> None:
        skipped = lc.cloud_smoke(self.ctx, "approved-lab", {"edge_enabled": False, "edge_api_invoke_url": None})
        self.assertEqual(len(skipped), 1)
        self.assertIsNone(skipped[0]["passed"])
        self.assertIn("skipped (not a pass)", skipped[0]["detail"])

        def fake_http(url: str, timeout: float = 5.0) -> dict:
            if url.endswith("/health"):
                return {"ok": True, "status": 200, "json": {"status": "UP"}, "text": "", "error": None}
            if url.endswith("/v1/products"):
                return {"ok": False, "status": 401, "json": None, "text": "", "error": None}
            raise AssertionError(url)

        with mock.patch.object(lc, "http_get", side_effect=fake_http):
            results = lc.cloud_smoke(self.ctx, "approved-lab", {
                "edge_enabled": True, "edge_api_invoke_url": "https://edge.example.invalid/",
            })
        self.assertEqual([row["name"] for row in results], ["edge-health", "edge-jwt-missing-token"])
        self.assertTrue(all(row["passed"] for row in results))

        with mock.patch.object(lc, "http_get", return_value={"ok": False, "status": 500, "json": None, "text": "err", "error": None}):
            failed = lc.cloud_smoke(self.ctx, "approved-lab", {
                "edge_enabled": True, "edge_api_invoke_url": "https://edge.example.invalid",
            })
        self.assertFalse(failed[0]["passed"])

    def test_collect_cloud_residual_with_mocked_aws_responses(self) -> None:
        invoked: list[str] = []

        def fake_aws(ctx: lc.EnvContext, profile: str, command_text: str, account: str, timeout: int = 45) -> subprocess.CompletedProcess[str]:
            invoked.append(command_text)
            if "s3api list-buckets" in command_text:
                return subprocess.CompletedProcess([], 0, json.dumps({"Buckets": [{"Name": "tf-aws-dev-logs"}]}), "")
            if "kms list-aliases" in command_text:
                return subprocess.CompletedProcess([], 0, json.dumps({"Aliases": []}), "")
            if "route53 list-hosted-zones" in command_text:
                return subprocess.CompletedProcess([], 255, "", "AccessDenied: mocked")
            if "ec2 describe-instances" in command_text:
                return subprocess.CompletedProcess([], 0, "not-json", "")
            return subprocess.CompletedProcess([], 0, json.dumps({"Items": []}), "")

        with mock.patch.object(lc, "run_policy_aws_command", side_effect=fake_aws):
            report = lc.collect_cloud_residual(self.ctx, "approved-lab", self.live)
        rows = {row["id"]: row for row in report["rows"]}
        self.assertEqual(len(rows), 20)  # 18 policy categories + protected-source + state-backend
        self.assertEqual(rows["s3"]["status"], "FOUND")
        self.assertIn("aws s3api list-buckets: 1 item(s)", rows["s3"]["detail"])
        self.assertIn("inspect object versions", rows["s3"]["manual_action"])
        self.assertEqual(rows["ecs"]["status"], "CLEAN")
        self.assertEqual(rows["dns-acm"]["status"], "UNKNOWN")
        self.assertEqual(rows["hashicorp-runtime-labs"]["status"], "UNKNOWN")
        self.assertEqual(rows["confluent-cloud"]["status"], "MANUAL_REVIEW")
        self.assertEqual(rows["ci-caches"]["status"], "MANUAL_REVIEW")
        self.assertEqual(rows["saas-trials"]["status"], "MANUAL_REVIEW")
        self.assertEqual(rows["protected-source"]["status"], "CLEAN")
        self.assertEqual(rows["state-backend"]["status"], "FOUND")
        self.assertTrue(rows["state-backend"]["expected"])
        self.assertFalse(report["zero_cost_claimed"])
        self.assertTrue(report["cloud_executed"])
        self.assertEqual(report["billing_lag_hours"], 24)
        self.assertEqual(report["summary"]["manual_review"], 3)
        self.assertEqual(report["summary"]["found"], 2)
        self.assertEqual(report["summary"]["unknown"], 2)
        self.assertEqual(report["summary"]["unexpected"], 3)  # s3 FOUND + dns UNKNOWN + hashicorp UNKNOWN
        self.assertEqual(len(invoked), 30)
        for command_text in invoked:
            tokens = lc.shlex.split(command_text)
            self.assertIsNone(lc.forbidden_policy_command(tokens))
        self.assertTrue(all("--profile" not in command and "delete-" not in command for command in invoked))

    def test_cloud_status_and_logs_use_read_only_calls_when_mocked(self) -> None:
        statuses = {
            "environment": "aws-dev", "aws_region": "us-east-1", "aws_account_id": "123456789012",
            "runtime_enabled": True, "runtime_service_count": 8, "runtime_cluster_name": "tf-aws-dev-cluster",
            "edge_enabled": True, "edge_api_invoke_url": "https://edge.invalid",
            "observability_alarm_count": 12, "bucket_count": 4,
        }
        aws_calls: list[list[str]] = []

        def fake_aws(ctx: lc.EnvContext, profile: str, service_args: list[str], timeout: int = 45,
                     check: bool = True) -> subprocess.CompletedProcess[str]:
            aws_calls.append(service_args)
            if service_args[0] == "resourcegroupstaggingapi":
                return subprocess.CompletedProcess([], 0, json.dumps({"ResourceTagMappingList": [{"ResourceARN": "arn:x"}]}), "")
            if service_args[:2] == ["ecs", "list-services"]:
                return subprocess.CompletedProcess([], 0, json.dumps({"serviceArns": ["arn:service/catalog"]}), "")
            if service_args[:2] == ["ecs", "describe-services"]:
                return subprocess.CompletedProcess([], 0, json.dumps({"services": [{
                    "serviceName": "catalog", "status": "ACTIVE", "desiredCount": 1,
                    "runningCount": 1, "pendingCount": 0,
                }]}), "")
            if service_args[:2] == ["logs", "filter-log-events"]:
                return subprocess.CompletedProcess([], 0, json.dumps({"events": [{
                    "timestamp": 1766000000000, "message": "mocked log line",
                }]}), "")
            raise AssertionError(service_args)

        args = argparse.Namespace(**vars(self.cloud_args))
        with mock.patch.object(lc, "ensure_cloud_preflight", return_value=self.live), \
                mock.patch.object(lc, "terraform_init"), \
                mock.patch.object(lc, "terraform_outputs", return_value=statuses), \
                mock.patch.object(lc, "run_aws", side_effect=fake_aws):
            rc_status = lc.cmd_status(self.ctx, args)
            self.assertEqual(rc_status, 0)
            self.assertEqual(aws_calls[0][:2], ["resourcegroupstaggingapi", "get-resources"])
            self.assertEqual(aws_calls[1][:2], ["ecs", "list-services"])
            self.assertEqual(aws_calls[2][:2], ["ecs", "describe-services"])

            aws_calls.clear()
            rc_logs = lc.cmd_logs(self.ctx, args)
            self.assertEqual(rc_logs, 0)
            self.assertEqual(len(aws_calls), 8)
            self.assertTrue(all(call[:2] == ["logs", "filter-log-events"] for call in aws_calls))
            for call in aws_calls:
                self.assertTrue(call[2].startswith("--log-group-name"))
        # No AWS mutation verbs occur.
        joined = " ".join(" ".join(call) for call in aws_calls)
        self.assertNotIn("delete", joined)
        self.assertNotIn("terminate", joined)


class WrapperAndScanTestCase(unittest.TestCase):
    def test_scripts_compile_and_no_secrets_in_project(self) -> None:
        for path in (LIFECYCLE_PY, PROJECT_ROOT / "probe_server.py"):
            completed = subprocess.run([sys.executable, "-m", "py_compile", str(path)], capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
        env_wrapper = ENV_WRAPPER.read_text(encoding="utf-8")
        self.assertTrue(env_wrapper.startswith("#!/usr/bin/env bash"))
        syntax = subprocess.run(["bash", "-n", str(ENV_WRAPPER)], capture_output=True, text=True)
        self.assertEqual(syntax.returncode, 0, syntax.stderr)
        secret_patterns = ("AKIA" + "IOSFODNN7EXAMPLE", "BEGIN RSA PRIVATE KEY", "aws_secret_access_key" + " =")
        for path in list(PROJECT_ROOT.glob("*.py")) + list(PROJECT_ROOT.glob("*.json")) + list(PROJECT_ROOT.glob("bin/*")):
            text = path.read_text(encoding="utf-8", errors="replace")
            for pattern in secret_patterns:
                self.assertNotIn(pattern, text, f"unexpected secret marker in {path}")
        for path in (PROJECT_ROOT / "lifecycle.py", PROJECT_ROOT / "probe_server.py"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("TO" + "DO", text)
            self.assertNotIn("FIX" + "ME", text)
            self.assertNotIn("HA" + "CK", text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
