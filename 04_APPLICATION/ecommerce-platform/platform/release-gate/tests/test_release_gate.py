#!/usr/bin/env python3
"""Offline tests for reference 56 release/deployment report gate and workflows.

No cloud SDK, credential or external network is used. Deployment/rollback
mechanics are tested with a deterministic fake `aws` executable in a temp dir;
post-deploy smoke is tested against a temporary loopback HTTP server.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_ROOT = PROJECT_ROOT.parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
SRC_ROOT = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_ROOT))

from release_gate.gate import (
    GateConfigurationError,
    canonical_bundle_digest,
    evaluate_bundle,
    load_policy,
    render_markdown,
)
from release_gate.promotion import verify_promotion
from release_gate.workflow_audit import audit_workflows

POLICY_PATH = PROJECT_ROOT / "config" / "release_gate_policy.json"
PASS_FIXTURE = PROJECT_ROOT / "fixtures" / "complete_pass_bundle.json"
BLOCKED_FIXTURE = PROJECT_ROOT / "fixtures" / "local_readiness_bundle.json"
WORKFLOWS_DIR = APP_ROOT / ".github" / "workflows"


def load_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict)
    return value


def pipeline_executed_bundle() -> dict:
    bundle = copy.deepcopy(load_json(PASS_FIXTURE))
    bundle["evidence_kind"] = "pipeline_executed"
    bundle["release"]["release_id"] = "unit-test-release-56"
    bundle["deployment"]["aws_account_id"] = "123456789012"
    bundle["deployment"]["services"] = bundle["deployment"]["services"][:2]
    return bundle


def write_bundle(directory: Path, bundle: dict, name: str = "bundle.json") -> Path:
    path = directory / name
    path.write_text(json.dumps(bundle, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


class GateEvaluationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = load_policy(POLICY_PATH)
        self.pass_bundle = load_json(PASS_FIXTURE)
        self.blocked_bundle = load_json(BLOCKED_FIXTURE)

    def test_policy_has_exact_mandatory_and_stage_sets(self) -> None:
        mandatory = self.policy["mandatory_categories"]
        self.assertEqual(len(mandatory), 19)
        self.assertEqual(len(set(mandatory)), 19)
        self.assertEqual(set(self.policy["pre_deploy_categories"]) | set(self.policy["post_deploy_categories"]), set(mandatory))
        self.assertEqual(self.policy["post_deploy_categories"], ["deployment_smoke", "teardown_residual", "rollback_evidence"])
        self.assertEqual(self.policy["coverage"]["target_percent"], 100.0)
        self.assertEqual(self.policy["workflow_policy"]["required_workflows"], ["ci.yml", "release-deploy.yml"])

    def test_synthetic_pass_fixture_is_rejected_without_test_fixture_flag(self) -> None:
        report = evaluate_bundle(self.pass_bundle, policy=self.policy, stage="final", workflows_dir=WORKFLOWS_DIR)
        self.assertEqual(report["gate_result"], "FAILED")
        self.assertTrue(report["deployment_blocked"])
        self.assertTrue(any("evidence_kind" in reason for reason in report["blocking_reasons"]))

    def test_complete_pass_fixture_passes_final_gate_in_explicit_test_fixture_mode(self) -> None:
        report = evaluate_bundle(
            self.pass_bundle,
            policy=self.policy,
            stage="final",
            allow_test_fixture=True,
            workflows_dir=WORKFLOWS_DIR,
            generated_at="2026-12-19T00:00:00Z",
        )
        self.assertEqual(report["gate_result"], "PASS")
        self.assertFalse(report["deployment_blocked"])
        self.assertTrue(report["human_approval_required"])
        self.assertEqual(report["release_approval"], "NOT_APPROVED_BY_GATE")
        self.assertTrue(report["test_fixture_mode"])
        self.assertTrue(report["workflow_audit"]["passed"])
        self.assertEqual(len(report["categories"]), 19)
        self.assertEqual(report["cloud_actions"], "NOT EXECUTED")
        markdown = render_markdown(report)
        self.assertIn("Deployment Report — Reference 56 — PASS", markdown)
        self.assertIn("never approves/releases", markdown)

    def test_local_readiness_bundle_fails_and_blocks_deployment(self) -> None:
        report = evaluate_bundle(self.blocked_bundle, policy=self.policy, stage="final", workflows_dir=WORKFLOWS_DIR)
        self.assertEqual(report["gate_result"], "FAILED")
        self.assertTrue(report["deployment_blocked"])
        statuses = {item["category"]: item["status"] for item in report["categories"]}
        self.assertEqual(set(statuses.values()), {"NOT_EXECUTED"})
        self.assertGreaterEqual(len(report["blocking_reasons"]), 19)

    def test_any_failed_skipped_missing_or_duplicate_category_blocks(self) -> None:
        bundle = copy.deepcopy(self.pass_bundle)
        bundle["checks"][0]["status"] = "FAIL"
        report = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(report["gate_result"], "FAILED")
        self.assertTrue(any("only PASS is allowed" in reason for reason in report["blocking_reasons"]))
        skipped = copy.deepcopy(self.pass_bundle)
        skipped["checks"][1]["status"] = "SKIPPED"
        self.assertEqual(evaluate_bundle(skipped, policy=self.policy, allow_test_fixture=True)["gate_result"], "FAILED")
        missing = copy.deepcopy(self.pass_bundle)
        missing["checks"] = missing["checks"][:-1]
        missing_report = evaluate_bundle(missing, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(missing_report["gate_result"], "FAILED")
        self.assertTrue(any("missing mandatory category" in reason for reason in missing_report["blocking_reasons"]))
        duplicate = copy.deepcopy(self.pass_bundle)
        duplicate["checks"].append(copy.deepcopy(duplicate["checks"][0]))
        duplicate_report = evaluate_bundle(duplicate, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(duplicate_report["gate_result"], "FAILED")
        self.assertTrue(any("duplicate mandatory category" in reason for reason in duplicate_report["blocking_reasons"]))

    def test_malformed_pass_check_fields_block(self) -> None:
        cases = [
            ("command", "", "command must be a non-empty"),
            ("exit_code", 1, "exit_code must be integer 0"),
            ("executed_at", "not-a-timestamp", "RFC3339"),
            ("duration_seconds", -1, "duration_seconds"),
            ("evidence_digest", "short", "evidence_digest"),
        ]
        for field, value, expected in cases:
            with self.subTest(field=field):
                bundle = copy.deepcopy(self.pass_bundle)
                bundle["checks"][0][field] = value
                report = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
                self.assertEqual(report["gate_result"], "FAILED")
                self.assertTrue(any(expected in reason for reason in report["blocking_reasons"]), report["blocking_reasons"])

    def test_coverage_below_target_requires_documented_exceptions(self) -> None:
        bundle = copy.deepcopy(self.pass_bundle)
        coverage = next(check for check in bundle["checks"] if check["category"] == "coverage")
        coverage["details"] = {"business_security_decision_coverage_percent": 99.0, "documented_exceptions": []}
        failed = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(failed["gate_result"], "FAILED")
        self.assertTrue(any("no documented per-file exceptions" in reason for reason in failed["blocking_reasons"]))
        coverage["details"]["documented_exceptions"] = [
            {
                "file": "services/order-service/src/main/java/Example.java",
                "reason": "defensive catch branch unreachable in local synthetic lab",
                "approved_by": "course-owner",
                "approval_reference": "approved-exception-001",
            }
        ]
        passed = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(passed["gate_result"], "PASS")
        self.assertEqual(len(passed["coverage_exceptions"]), 1)
        coverage["details"]["documented_exceptions"] = [{"file": "x"}]
        malformed = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(malformed["gate_result"], "FAILED")
        self.assertTrue(any("missing required fields" in reason for reason in malformed["blocking_reasons"]))

    def test_digest_claims_and_rollback_evidence_guards(self) -> None:
        bundle = copy.deepcopy(self.pass_bundle)
        promotion = next(check for check in bundle["checks"] if check["category"] == "immutable_image_digest_promotion")
        promotion["details"]["promoted_digest"] = "sha256:" + "d" * 64
        report = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(report["gate_result"], "FAILED")
        self.assertTrue(any("promoted_digest must match" in reason for reason in report["blocking_reasons"]))
        for key in (
            "zero_cost_claimed",
            "feature_parity_claimed",
            "cross_cloud_equivalence_claimed",
            "end_to_end_quantum_safe_claimed",
        ):
            bundle = copy.deepcopy(self.pass_bundle)
            bundle["release"][key] = True
            claim_report = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
            self.assertEqual(claim_report["gate_result"], "FAILED")
            self.assertTrue(any(key in reason for reason in claim_report["blocking_reasons"]))
        bundle = copy.deepcopy(self.pass_bundle)
        teardown = next(check for check in bundle["checks"] if check["category"] == "teardown_residual")
        teardown["details"]["zero_cost_claimed"] = True
        self.assertEqual(evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)["gate_result"], "FAILED")
        bundle = copy.deepcopy(self.pass_bundle)
        pqc = next(check for check in bundle["checks"] if check["category"] == "pqc_label_evidence")
        pqc["details"]["end_to_end_quantum_safe_claim"] = True
        self.assertEqual(evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)["gate_result"], "FAILED")
        bundle = copy.deepcopy(self.pass_bundle)
        rollback = next(check for check in bundle["checks"] if check["category"] == "rollback_evidence")
        rollback["details"]["previous_image_digest"] = bundle["release"]["image_digest"]
        self.assertEqual(evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)["gate_result"], "FAILED")

    def test_pre_deploy_stage_requires_only_pre_deploy_categories_and_keeps_post_pending(self) -> None:
        bundle = copy.deepcopy(self.pass_bundle)
        bundle["checks"] = [check for check in bundle["checks"] if check["category"] in self.policy["pre_deploy_categories"]]
        report = evaluate_bundle(bundle, policy=self.policy, stage="pre-deploy", allow_test_fixture=True, workflows_dir=WORKFLOWS_DIR)
        self.assertEqual(report["gate_result"], "PASS")
        pending = [item for item in report["categories"] if item["status"] == "POST_DEPLOY_PENDING"]
        self.assertEqual(len(pending), 3)
        bundle_failed = copy.deepcopy(bundle)
        bundle_failed["checks"][0]["status"] = "FAIL"
        failed = evaluate_bundle(bundle_failed, policy=self.policy, stage="pre-deploy", allow_test_fixture=True)
        self.assertEqual(failed["gate_result"], "FAILED")

    def test_invalid_policy_reference_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_policy = Path(tmp) / "policy.json"
            bad_policy.write_text(json.dumps({"schema_version": 1, "reference": "55"}), encoding="utf-8")
            with self.assertRaises(GateConfigurationError):
                load_policy(bad_policy)


class WorkflowAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = load_policy(POLICY_PATH)

    def test_real_workflows_are_pinned_oidc_and_manual_environment_protected(self) -> None:
        report = audit_workflows(WORKFLOWS_DIR, policy=self.policy)
        self.assertTrue(report["passed"], report["errors"])
        self.assertEqual(report["workflows"][0]["file"], "ci.yml")
        self.assertTrue(report["manual_environment_approval_required"])
        self.assertEqual(report["cloud_actions"], "NOT EXECUTED")
        self.assertIn("release-deploy.yml", [item["file"] for item in report["workflows"]])

    def test_unpinned_action_static_credentials_and_missing_release_controls_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            temp_dir = Path(tmp)
            shutil.copy(WORKFLOWS_DIR / "ci.yml", temp_dir / "ci.yml")
            shutil.copy(WORKFLOWS_DIR / "release-deploy.yml", temp_dir / "release-deploy.yml")
            ci_path = temp_dir / "ci.yml"
            ci_text = ci_path.read_text(encoding="utf-8").replace(
                "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
                "actions/checkout@v7.0.1",
            )
            ci_path.write_text(ci_text, encoding="utf-8")
            unpinned = audit_workflows(temp_dir, policy=self.policy)
            self.assertFalse(unpinned["passed"])
            self.assertTrue(any("not pinned" in error for error in unpinned["errors"]))
            static_credential_token = "AWS_ACCESS_KEY" + "_ID"
            ci_path.write_text(
                ci_text.replace("actions/checkout@v7.0.1", "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1")
                + f"\n# {static_credential_token}\n",
                encoding="utf-8",
            )
            static_creds = audit_workflows(temp_dir, policy=self.policy)
            self.assertFalse(static_creds["passed"])
            self.assertTrue(any("forbidden static credential" in error for error in static_creds["errors"]))
            shutil.copy(WORKFLOWS_DIR / "ci.yml", ci_path)
            release_path = temp_dir / "release-deploy.yml"
            release_text = release_path.read_text(encoding="utf-8")
            release_text = release_text.replace("environment:\n      name: ${{ inputs.environment }}", "environment: null\n      name: ${{ inputs.environment }}")
            release_path.write_text(release_text, encoding="utf-8")
            # Even if YAML still parses oddly, the audit must fail on missing protected environment/controls.
            missing_env = audit_workflows(temp_dir, policy=self.policy)
            self.assertFalse(missing_env["passed"])


class RecordingAndPromotionTests(unittest.TestCase):
    def test_run_and_record_executes_real_command_and_records_pass_or_fail(self) -> None:
        script = PROJECT_ROOT / "scripts" / "run_and_record.py"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            bundle_path = tmp_dir / "bundle.json"
            digest = "sha256:" + "a" * 64
            init = subprocess.run(
                [
                    sys.executable, str(script), "--bundle", str(bundle_path), "--init",
                    "--release-id", "test-release", "--git-sha", "c" * 40,
                    "--image-digest", digest, "--environment", "aws-dev",
                ],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(init.returncode, 0, init.stderr)
            record = subprocess.run(
                [
                    sys.executable, str(script), "--bundle", str(bundle_path),
                    "--category", "security_policy_scans", "--name", "real harmless command",
                    "--command", f"{shlex.quote(sys.executable)} -c 'print(56)'",
                ],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(record.returncode, 0, record.stderr)
            bundle = load_json(bundle_path)
            check = bundle["checks"][0]
            self.assertEqual(check["status"], "PASS")
            self.assertEqual(check["exit_code"], 0)
            self.assertRegex(check["evidence_digest"], r"^[0-9a-f]{64}$")
            self.assertTrue((tmp_dir / "evidence" / "security_policy_scans.log").is_file())
            fail = subprocess.run(
                [
                    sys.executable, str(script), "--bundle", str(bundle_path),
                    "--category", "integration", "--name", "intentional failure check",
                    "--command", f"{shlex.quote(sys.executable)} -c 'raise SystemExit(7)'",
                ],
                text=True, capture_output=True, check=False,
            )
            self.assertNotEqual(fail.returncode, 0)
            bundle = load_json(bundle_path)
            failed = next(item for item in bundle["checks"] if item["category"] == "integration")
            self.assertEqual(failed["status"], "FAIL")
            self.assertEqual(failed["exit_code"], 7)

    def test_verify_promotion_accepts_consistent_pipeline_executed_bundle_and_rejects_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            bundle = pipeline_executed_bundle()
            bundle_path = write_bundle(tmp_dir, bundle)
            report_path = tmp_dir / "report.json"
            report = evaluate_bundle(bundle, policy=load_policy(POLICY_PATH), stage="pre-deploy", workflows_dir=WORKFLOWS_DIR)
            report_path.write_text(json.dumps(report, sort_keys=True), encoding="utf-8")
            passed, summary, errors = verify_promotion(
                bundle_path, report_path,
                expected_sha=bundle["release"]["git_sha"],
                expected_digest=bundle["release"]["image_digest"],
                expected_environment="aws-dev",
            )
            self.assertTrue(passed, errors)
            self.assertEqual(summary["bundle_digest"], canonical_bundle_digest(bundle))
            wrong_digest = "sha256:" + "d" * 64
            failed, _, mismatch_errors = verify_promotion(
                bundle_path, report_path,
                expected_sha=bundle["release"]["git_sha"],
                expected_digest=wrong_digest,
                expected_environment="aws-dev",
            )
            self.assertFalse(failed)
            self.assertTrue(any("image_digest does not match" in error for error in mismatch_errors))


class DeployAndSmokeHelperTests(unittest.TestCase):
    def _fake_aws(self, directory: Path) -> tuple[Path, Path]:
        log_path = directory / "fake-aws.log"
        script = directory / "aws"
        script.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "from pathlib import Path\n"
            "args = sys.argv[1:]\n"
            "log = Path(os.environ.get('FAKE_AWS_LOG', 'fake-aws.log'))\n"
            "with log.open('a', encoding='utf-8') as handle:\n"
            "    handle.write(json.dumps(args) + '\\n')\n"
            "if args[:2] == ['sts', 'get-caller-identity']:\n"
            "    print(json.dumps({'Account': '123456789012', 'Arn': 'arn:aws:sts::123456789012:assumed-role/release/session'}))\n"
            "elif args[:2] == ['ecs', 'describe-services']:\n"
            "    svc = args[args.index('--services') + 1]\n"
            "    print(json.dumps({'services': [{'status': 'ACTIVE', 'taskDefinition': f'arn:aws:ecs:us-east-1:123456789012:task-definition/{svc}:1'}]}))\n"
            "elif args[:2] == ['ecs', 'describe-task-definition']:\n"
            "    name = args[args.index('--task-definition') + 1].split('/')[-1].split(':')[0]\n"
            "    print(json.dumps({'taskDefinition': {'taskDefinitionArn': args[args.index('--task-definition') + 1], 'revision': 1, 'status': 'ACTIVE', 'requiresAttributes': [], 'compatibilities': ['EC2','FARGATE'], 'registeredAt': '2026-12-19T00:00:00Z', 'registeredBy': 'arn:test', 'family': name, 'networkMode': 'awsvpc', 'requiresCompatibilities': ['FARGATE'], 'cpu': '256', 'memory': '512', 'containerDefinitions': [{'name': name, 'image': '000000000000.dkr.ecr.us-east-1.amazonaws.com/tf-aws-dev/' + name.replace('-service','') + '@sha256:' + 'b'*64, 'essential': True}]}}))\n"
            "elif args[:2] == ['ecs', 'register-task-definition']:\n"
            "    path = args[args.index('--cli-input-json') + 1].replace('file://', '')\n"
            "    payload = json.loads(Path(path).read_text())\n"
            "    family = payload.get('family', 'unknown')\n"
            "    print(json.dumps({'taskDefinition': {'taskDefinitionArn': f'arn:aws:ecs:us-east-1:123456789012:task-definition/{family}:2'}}))\n"
            "else:\n"
            "    print('{}')\n",
            encoding="utf-8",
        )
        os.chmod(script, 0o755)
        return script, log_path

    def test_deploy_plan_is_offline_and_apply_requires_approval(self) -> None:
        deploy_script = PROJECT_ROOT / "scripts" / "deploy_release.py"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            bundle = pipeline_executed_bundle()
            bundle_path = write_bundle(tmp_dir, bundle)
            report = evaluate_bundle(bundle, policy=load_policy(POLICY_PATH), stage="pre-deploy", workflows_dir=WORKFLOWS_DIR)
            report_path = tmp_dir / "report.json"
            report_path.write_text(json.dumps(report, sort_keys=True), encoding="utf-8")
            base = [
                sys.executable, str(deploy_script), "--bundle", str(bundle_path), "--report", str(report_path),
                "--expected-sha", bundle["release"]["git_sha"],
                "--expected-digest", bundle["release"]["image_digest"],
                "--expected-environment", "aws-dev", "--evidence-dir", str(tmp_dir / "evidence"),
            ]
            plan = subprocess.run(base, text=True, capture_output=True, check=False)
            self.assertEqual(plan.returncode, 0, plan.stderr)
            plan_payload = json.loads(plan.stdout)
            self.assertEqual(plan_payload["mode"], "plan")
            self.assertEqual(plan_payload["cloud_actions"], "NOT_EXECUTED_BY_PLAN")
            self.assertEqual(len(plan_payload["deployment"]["services"]), 2)
            env = os.environ.copy()
            env.pop("RELEASE_APPROVED", None)
            blocked = subprocess.run(base + ["--apply"], text=True, capture_output=True, check=False, env=env)
            self.assertNotEqual(blocked.returncode, 0)
            self.assertIn("RELEASE_APPROVED=1", blocked.stderr)

    def test_deploy_apply_and_rollback_with_fake_aws_executable(self) -> None:
        deploy_script = PROJECT_ROOT / "scripts" / "deploy_release.py"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            fake_aws, aws_log = self._fake_aws(tmp_dir)
            bundle = pipeline_executed_bundle()
            bundle_path = write_bundle(tmp_dir, bundle)
            report = evaluate_bundle(bundle, policy=load_policy(POLICY_PATH), stage="pre-deploy", workflows_dir=WORKFLOWS_DIR)
            report_path = tmp_dir / "report.json"
            report_path.write_text(json.dumps(report, sort_keys=True), encoding="utf-8")
            env = os.environ.copy()
            env["RELEASE_APPROVED"] = "1"
            env["FAKE_AWS_LOG"] = str(aws_log)
            evidence_dir = tmp_dir / "evidence"
            base = [
                sys.executable, str(deploy_script), "--bundle", str(bundle_path), "--report", str(report_path),
                "--expected-sha", bundle["release"]["git_sha"],
                "--expected-digest", bundle["release"]["image_digest"],
                "--expected-environment", "aws-dev", "--evidence-dir", str(evidence_dir),
                "--aws-bin", str(fake_aws),
            ]
            applied = subprocess.run(base + ["--apply"], text=True, capture_output=True, check=False, env=env)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            evidence = load_json(evidence_dir / "deployment-evidence.json")
            self.assertTrue(evidence["applied"])
            self.assertEqual(evidence["image_digest"], bundle["release"]["image_digest"])
            self.assertEqual(len(evidence["services"]), 2)
            calls = [json.loads(line) for line in aws_log.read_text(encoding="utf-8").splitlines()]
            self.assertTrue(any(call[:2] == ["ecs", "register-task-definition"] for call in calls))
            self.assertTrue(any(call[:2] == ["ecs", "update-service"] for call in calls))
            rollback_env = env.copy()
            rollback_env.pop("RELEASE_APPROVED", None)
            rollback_env["RELEASE_ROLLBACK_APPROVED"] = "1"
            rolled_back = subprocess.run(
                base + ["--rollback", "--deployment-evidence", str(evidence_dir / "deployment-evidence.json")],
                text=True, capture_output=True, check=False, env=rollback_env,
            )
            self.assertEqual(rolled_back.returncode, 0, rolled_back.stderr)
            rollback = load_json(evidence_dir / "rollback-evidence.json")
            self.assertTrue(rollback["rollback_verified"])
            self.assertTrue(rollback["manual_rollback"])

    def test_post_deploy_smoke_against_loopback_http_server(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: object) -> None:
                return

            def do_GET(self) -> None:
                body = json.dumps({"status": "UP"}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_address[1]}/health/ready"
            output = Path(tempfile.mkdtemp(prefix="rg-smoke-")) / "smoke.json"
            result = subprocess.run(
                [
                    sys.executable, str(PROJECT_ROOT / "scripts" / "verify_post_deploy.py"),
                    "--url", url, "--output", str(output),
                ],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = load_json(output)
            self.assertTrue(payload["smoke_passed"])
            self.assertEqual(payload["checks_count"], 1)
            shutil.rmtree(output.parent, ignore_errors=True)
        finally:
            server.shutdown()
            thread.join(timeout=5)
            server.server_close()


if __name__ == "__main__":
    unittest.main()
