#!/usr/bin/env python3
"""Offline tests for reference 58 HashiCorp non-Vault ecosystem lab.

No Docker daemon, HashiCorp product binary, AWS credential or cloud API is used.
These tests validate local configs, Terraform module guardrails, unsafe-mutation
rejection and the comparison-only/ECS-primary decision boundary.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = LAB_ROOT.parents[3]
TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
SCRIPTS = LAB_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from validate_ecosystem import (
    MODULES,
    REQUIRED_TAGS,
    validate_configs,
    validate_ecosystem,
    validate_terraform_tree,
)


class HashiCorpEcosystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = validate_ecosystem()

    def test_local_validator_passes_and_cloud_actions_stay_not_executed(self) -> None:
        self.assertTrue(self.report["passed"], self.report["errors"])
        self.assertEqual(self.report["reference"], "58")
        self.assertTrue(self.report["local_lab_only"])
        self.assertEqual(self.report["product_binaries_executed"], "NOT EXECUTED")
        self.assertEqual(self.report["cloud_actions"], "NOT EXECUTED")
        self.assertGreater(self.report["checks_passed"], 250)
        for section in self.report["sections"]:
            self.assertTrue(section["passed"], section["errors"])
            self.assertGreater(section["checks_passed"], 0)

    def test_consul_is_discovery_health_non_secret_kv_and_default_deny(self) -> None:
        consul = (LAB_ROOT / "consul/consul.hcl").read_text(encoding="utf-8")
        for token in (
            'server     = true',
            'bootstrap_expect = 1',
            'bind_addr  = "127.0.0.1"',
            'client_addr = "127.0.0.1"',
            'default_policy = "deny"',
            'enable_local_script_checks = false',
            'connect {',
            'ui_config {',
            'enabled = false',
        ):
            self.assertIn(token, consul)
        agent = (LAB_ROOT / "consul/agent-service.hcl").read_text(encoding="utf-8")
        for token in ('name    = "ecom-probe"', '/health/ready', 'interval = "10s"', 'timeout  = "2s"'):
            self.assertIn(token, agent)
        kv = json.loads((LAB_ROOT / "consul/kv-non-secret.json").read_text(encoding="utf-8"))
        self.assertEqual(kv["feature"]["orders"]["checkout_enabled"], "false")
        kv_text = json.dumps(kv).lower()
        for forbidden in ("password", "secret", "token", "private_key"):
            self.assertNotIn(forbidden, kv_text)
        intentions = (LAB_ROOT / "consul/config-entries/intentions.hcl").read_text(encoding="utf-8")
        self.assertIn('Name   = "ecom-order"', intentions)
        self.assertIn('Action = "allow"', intentions)
        self.assertIn('Name   = "*"', intentions)
        self.assertIn('Action = "deny"', intentions)

    def test_packer_is_pinned_checksum_verified_hardened_and_ec2_only(self) -> None:
        packer = (LAB_ROOT / "packer/hashicorp-ecosystem.pkr.hcl").read_text(encoding="utf-8")
        for token in (
            'source  = "github.com/hashicorp/amazon"',
            'version = "= 1.8.4"',
            'base_image_checksum',
            'consul_sha256',
            'boundary_sha256',
            'nomad_sha256',
            'source_ami                  = var.source_ami',
            'associate_public_ip_address = false',
            'encrypt_boot                = true',
            'kms_key_id                  = var.kms_key_id',
            'http_tokens                 = "required"',
            'script = "install-components.sh"',
        ):
            self.assertIn(token, packer)
        self.assertNotIn(":latest", packer)
        self.assertNotIn("ssh_password", packer)
        for tag in REQUIRED_TAGS:
            self.assertIn(tag, packer)
        script = (LAB_ROOT / "packer/install-components.sh").read_text(encoding="utf-8")
        for token in ("sha256sum --check --status -", "install_binary consul", "install_binary boundary", "install_binary nomad", "systemctl daemon-reload"):
            self.assertIn(token, script)
        packer_module = (TF_ROOT / "modules/hashicorp-packer/main.tf").read_text(encoding="utf-8")
        self.assertIn('var.target_workload == "ec2"', packer_module)
        self.assertIn('var.scan_result == "PASS"', packer_module)
        self.assertIn("var.ami_id != var.source_ami_id", packer_module)
        self.assertNotIn("Action = \"*\"", packer_module)

    def test_boundary_is_operator_access_with_vault_env_broker_not_app_auth(self) -> None:
        for filename in ("boundary/controller.hcl", "boundary/worker.hcl"):
            text = (LAB_ROOT / filename).read_text(encoding="utf-8")
            self.assertIn('address = "https://vault.ecom.internal:8200"', text)
            self.assertIn('token   = "env://BOUNDARY_VAULT_TOKEN"', text)
            self.assertIn("vault {", text)
            self.assertNotIn("hvs.", text)
        controller = (LAB_ROOT / "boundary/controller.hcl").read_text(encoding="utf-8")
        self.assertIn('url = "env://BOUNDARY_DATABASE_URL"', controller)
        self.assertIn('purpose     = "api"', controller)
        boundary_module = (TF_ROOT / "modules/boundary/main.tf").read_text(encoding="utf-8")
        self.assertIn('associate_public_ip_address = false', boundary_module)
        self.assertIn('http_tokens                 = "required"', boundary_module)
        boundary_outputs = (TF_ROOT / "modules/boundary/outputs.tf").read_text(encoding="utf-8")
        self.assertIn('output "application_auth_replaced"', boundary_outputs)
        self.assertIn("value       = false", boundary_outputs)
        self.assertNotIn("token   = \"", (TF_ROOT / "modules/boundary/user_data.sh.tftpl").read_text(encoding="utf-8").replace('token   = "env://BOUNDARY_VAULT_TOKEN"', ""))

    def test_nomad_is_comparison_only_and_ecs_fargate_remains_primary(self) -> None:
        server = (LAB_ROOT / "nomad/server.hcl").read_text(encoding="utf-8")
        client = (LAB_ROOT / "nomad/client.hcl").read_text(encoding="utf-8")
        job = (LAB_ROOT / "nomad/probe.nomad.hcl").read_text(encoding="utf-8")
        self.assertIn("comparison-only", server.lower())
        self.assertIn("ecs fargate remains the primary", server.lower())
        self.assertIn("comparison-only", client.lower())
        self.assertIn("server {", server)
        self.assertIn("bootstrap_expect = 1", server)
        self.assertIn("client {", client)
        self.assertIn('driver = "docker"', job)
        self.assertIn("@sha256:", job)
        self.assertNotIn(":latest", job)
        module = (TF_ROOT / "modules/nomad-lab/main.tf").read_text(encoding="utf-8")
        self.assertIn('var.primary_runtime == "ecs-fargate"', module)
        self.assertIn("var.comparison_only == true", module)
        variables = (TF_ROOT / "modules/nomad-lab/variables.tf").read_text(encoding="utf-8")
        self.assertIn('var.primary_runtime == "ecs-fargate"', variables)
        self.assertIn("var.comparison_only == true", variables)

    def test_terraform_modules_are_bounded_private_and_not_wired_into_aws_dev(self) -> None:
        tf_report = validate_terraform_tree(TF_ROOT)
        self.assertTrue(tf_report["passed"], tf_report["errors"])
        self.assertEqual(tf_report["modules"], list(MODULES))
        for module in ("consul", "boundary", "nomad-lab"):
            main = (TF_ROOT / "modules" / module / "main.tf").read_text(encoding="utf-8")
            self.assertIn("associate_public_ip_address = false", main)
            self.assertIn('http_tokens                 = "required"', main)
            self.assertIn("encrypted             = true", main)
            self.assertIn("aws_vpc_security_group_ingress_rule", main)
            self.assertNotIn("ingress {", main)
            self.assertNotIn("egress {", main)
        lab_main = (TF_ROOT / "labs/58-hashicorp-ecosystem/main.tf").read_text(encoding="utf-8")
        for module in MODULES:
            self.assertIn(f"../../modules/{module}", lab_main)
        self.assertGreaterEqual(lab_main.count("tags"), 4)
        aws_dev_main = (TF_ROOT / "environments/aws-dev/main.tf").read_text(encoding="utf-8")
        for marker in ("modules/consul", "modules/boundary", "modules/nomad-lab", "modules/hashicorp-packer", "58-hashicorp-ecosystem"):
            self.assertNotIn(marker, aws_dev_main)
        lock = (TF_ROOT / "labs/58-hashicorp-ecosystem/.terraform.lock.hcl").read_text(encoding="utf-8")
        self.assertIn('version     = "6.75.0"', lock)
        tests = (TF_ROOT / "labs/58-hashicorp-ecosystem/tests/hashicorp_ecosystem.tftest.hcl").read_text(encoding="utf-8")
        self.assertIn('mock_provider "aws" {}', tests)
        self.assertGreaterEqual(tests.count('\nrun "'), 8)

    def test_config_validator_rejects_unsafe_mutations(self) -> None:
        def mutate(relative: str, mutator) -> dict:
            with tempfile.TemporaryDirectory() as temp_dir:
                root = Path(temp_dir) / "hashicorp-ecosystem"
                shutil.copytree(LAB_ROOT, root, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".terraform"))
                target = root / relative
                mutator(target)
                return validate_configs(root)

        def replace_text(old: str, new: str):
            def apply(path: Path) -> None:
                text = path.read_text(encoding="utf-8")
                self.assertIn(old, text)
                path.write_text(text.replace(old, new), encoding="utf-8")
            return apply

        def add_secret_key(path: Path) -> None:
            data = json.loads(path.read_text(encoding="utf-8"))
            data["feature"]["database"] = {"password": "synthetic-but-forbidden-value"}
            path.write_text(json.dumps(data), encoding="utf-8")

        mutations = [
            ("consul non-loopback bind", "consul/consul.hcl", replace_text('bind_addr  = "127.0.0.1"', 'bind_addr  = "0.0.0.0"')),
            ("consul KV secret key", "consul/kv-non-secret.json", add_secret_key),
            ("packer unpinned plugin", "packer/hashicorp-ecosystem.pkr.hcl", replace_text('version = "= 1.8.4"', 'version = "~> 1.8.0"')),
            (
                "boundary literal vault token",
                "boundary/controller.hcl",
                replace_text(
                    'token   = "env://BOUNDARY_VAULT_TOKEN"',
                    "token   = " + chr(34) + "BLOCKED_LITERAL_TOKEN_VALUE" + chr(34),
                ),
            ),
            ("nomad primary-runtime claim", "nomad/server.hcl", replace_text("ECS Fargate remains the primary platform runtime", "Nomad is the primary platform runtime")),
            ("readme drops NOT EXECUTED", "README.md", replace_text("NOT EXECUTED", "EXECUTED")),
        ]
        for label, relative, mutator in mutations:
            with self.subTest(mutation=label):
                report = mutate(relative, mutator)
                self.assertFalse(report["passed"], label)
                self.assertTrue(report["errors"], label)

    def test_terraform_validator_rejects_unsafe_module_mutations(self) -> None:
        def mutate(relative: str, old: str, new: str) -> dict:
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_tf = Path(temp_dir) / "terraform"
                for module in MODULES:
                    shutil.copytree(TF_ROOT / "modules" / module, temp_tf / "modules" / module)
                shutil.copytree(TF_ROOT / "labs/58-hashicorp-ecosystem", temp_tf / "labs/58-hashicorp-ecosystem")
                target = temp_tf / relative
                text = target.read_text(encoding="utf-8")
                self.assertIn(old, text)
                target.write_text(text.replace(old, new), encoding="utf-8")
                return validate_terraform_tree(temp_tf)

        mutations = [
            ("consul public IP", "modules/consul/main.tf", "associate_public_ip_address = false", "associate_public_ip_address = true"),
            ("packer failed scan allowed", "modules/hashicorp-packer/main.tf", 'var.scan_result == "PASS"', 'var.scan_result == "FAIL"'),
            ("nomad primary changed", "modules/nomad-lab/main.tf", 'var.primary_runtime == "ecs-fargate"', 'var.primary_runtime == "nomad"'),
            ("boundary non-https vault", "modules/boundary/main.tf", 'startswith(var.vault_addr, "https://")', 'startswith(var.vault_addr, "http://")'),
            ("lab lockfile unpinned", "labs/58-hashicorp-ecosystem/.terraform.lock.hcl", 'version     = "6.75.0"', 'version     = "6.0.0"'),
        ]
        for label, relative, old, new in mutations:
            with self.subTest(mutation=label):
                report = mutate(relative, old, new)
                self.assertFalse(report["passed"], label)
                self.assertTrue(report["errors"], label)


if __name__ == "__main__":
    unittest.main()
