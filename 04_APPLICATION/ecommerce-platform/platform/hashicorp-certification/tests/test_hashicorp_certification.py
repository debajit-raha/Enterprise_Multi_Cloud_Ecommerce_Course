#!/usr/bin/env python3
"""Offline tests for reference 59 HashiCorp certification hands-on path.

No Docker daemon, HashiCorp product binary, Packer build, AWS credential or
cloud API is used. These tests validate local configs, drill plans, official
source-verification boundary, Terraform integration contracts, unsafe-mutation
rejection and the read-only planner.
"""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = LAB_ROOT.parents[3]
TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
SCRIPTS = LAB_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from plan_drills import PRODUCTS, STATUS_LINE, build_plan
from validate_certification_lab import (
    CLOUD_VAULT_LAB,
    INTEGRATION_MODULES,
    REQUIRED_OFFICIAL_URLS,
    run_policy_mutation_checks,
    run_terraform_integration_mutation_checks,
    validate_certification_lab,
    validate_terraform_integration,
)


class HashiCorpCertificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = validate_certification_lab()

    def test_local_validator_passes_and_execution_statuses_not_executed(self) -> None:
        self.assertTrue(self.report["passed"], self.report["errors"])
        self.assertEqual(self.report["reference"], "59")
        self.assertTrue(self.report["local_lab_only"])
        for key in ("product_binaries_executed", "docker_drills_executed", "packer_build_executed", "cloud_actions"):
            self.assertEqual(self.report[key], "NOT EXECUTED", key)
        self.assertGreater(self.report["checks_passed"], 350)
        for section in self.report["sections"]:
            self.assertTrue(section["passed"], section["errors"])
            self.assertGreater(section["checks_passed"], 100)

    def test_catalog_requires_official_verification_and_preserves_boundaries(self) -> None:
        catalog = json.loads((LAB_ROOT / "catalog/certification-map.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["reference"], "59")
        self.assertEqual(catalog["status"], "LOCAL_OFFLINE_HANDS_ON_PATH_ONLY")
        official = catalog["official_source_verification"]
        self.assertTrue(official["required_before_study_or_lab"])
        self.assertEqual(official["status"], "NOT EXECUTED")
        self.assertFalse(official["exam_versions_claimed"])
        for url in REQUIRED_OFFICIAL_URLS:
            self.assertIn(url, official["official_urls"])
        self.assertIn("question dump", official["note"].lower())
        decision = catalog["runtime_decision"]
        self.assertEqual(decision["primary_runtime"], "ecs-fargate")
        self.assertIn("reference 43", decision["vault_secret_manager"])
        self.assertIn("non-secret", decision["consul_kv"].lower())
        self.assertIn("EC2", decision["packer_scope"])
        self.assertIn("Fargate", decision["packer_scope"])
        self.assertIn("never", decision["packer_scope"].lower())
        self.assertIn("operator access", decision["boundary_scope"])
        self.assertIn("OIDC/JWT", decision["boundary_scope"])
        self.assertIn("comparison-only", decision["nomad_scope"])
        self.assertIn("ADR", decision["nomad_scope"])
        self.assertEqual(decision["aws_cloud_actions"], "NOT EXECUTED")
        self.assertIn("hashicorp-vault", catalog["products"]["vault"]["terraform_integration"])
        self.assertIn("NOT CREATED", catalog["products"]["vault"]["terraform_integration"])
        self.assertIn("reference 43", catalog["products"]["vault"]["terraform_integration"])
        for module in INTEGRATION_MODULES:
            product = "packer" if module == "hashicorp-packer" else ("nomad" if module == "nomad-lab" else module)
            self.assertIn(f"modules/{module}", catalog["products"][product]["terraform_integration"])

    def test_all_drills_are_not_executed_loopback_and_time_boxed(self) -> None:
        for product in PRODUCTS:
            drill = json.loads((LAB_ROOT / f"drills/{product}.json").read_text(encoding="utf-8"))
            self.assertEqual(drill["status"], "NOT EXECUTED", product)
            self.assertTrue(drill["local_only"], product)
            self.assertEqual(drill["reference"], "59", product)
            self.assertTrue(drill["official_exam_version"].startswith("VERIFY_OFFICIAL_HASHICORP_SOURCE"), product)
            self.assertGreaterEqual(drill["time_box_minutes"], 10, product)
            self.assertLessEqual(drill["time_box_minutes"], 120, product)
            self.assertGreaterEqual(len(drill["steps"]), 3, product)
            self.assertGreaterEqual(len(drill["negative_drills"]), 2, product)
            self.assertGreaterEqual(len(drill["revocation_and_teardown"]), 1, product)
            self.assertGreaterEqual(len(drill["residual_checks"]), 4, product)
            self.assertGreaterEqual(len(drill["ui_cli_navigation"]), 3, product)
            self.assertTrue(any("NOT EXECUTED" in item for item in drill["honest_limits"]), product)
            commands = [command for step in drill["steps"] + drill["negative_drills"] for command in step["commands"]]
            for step in drill["revocation_and_teardown"]:
                commands.extend(step["commands"])
            for command in commands:
                lowered = command.lower()
                for forbidden in ("terraform apply", "terraform destroy", "gcloud ", "packer build", "docker push", "kubectl ", ":latest", "--privileged"):
                    self.assertNotIn(forbidden, lowered, f"{product}: {command}")
                if "docker run" in command:
                    self.assertIn("127.0.0.1:", command, f"{product}: {command}")
                if "0.0.0.0" in command:
                    self.assertIn("VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200", command, f"{product}: {command}")
                    self.assertIn("-p 127.0.0.1:18200:8200", command, f"{product}: {command}")
            joined = " ".join(commands)
            if product == "packer":
                self.assertIn("rm -rf", joined, product)
                self.assertIn("ecom-cert-packer", joined, product)
            else:
                self.assertIn("docker rm -f", joined, product)
            self.assertIn("unset ", joined, product)
            residual = " ".join(drill["residual_checks"])
            self.assertIn("docker ps", residual, product)
            self.assertIn("No cloud resource", residual, product)
        vault_commands = " ".join(
            command for step in json.loads((LAB_ROOT / "drills/vault.json").read_text(encoding="utf-8"))["steps"]
            for command in step["commands"]
        )
        self.assertIn("hashicorp/vault@sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6", vault_commands)
        self.assertIn("--log-driver none", vault_commands)

    def test_vault_policies_db_roles_leases_and_audit_guardrails(self) -> None:
        order_policy = (LAB_ROOT / "vault/policies/order-service-readonly.hcl").read_text(encoding="utf-8")
        payment_policy = (LAB_ROOT / "vault/policies/payment-service-isolated.hcl").read_text(encoding="utf-8")
        for policy in (order_policy, payment_policy):
            self.assertNotIn('path "*"', policy)
            self.assertNotIn("sudo", policy.lower())
            self.assertIn('capabilities = ["read"]', policy)
            self.assertIn('capabilities = ["deny"]', policy)
        self.assertIn('path "secret/data/ecom/cert/payment/*"', order_policy)
        self.assertIn('path "secret/data/ecom/cert/order/*"', payment_policy)
        roles = json.loads((LAB_ROOT / "vault/database-roles.json").read_text(encoding="utf-8"))["roles"]
        for role_name in ("cert-order-readonly", "cert-payment-owner"):
            role = roles[role_name]
            self.assertEqual(role["default_ttl"], "5m")
            self.assertEqual(role["max_ttl"], "15m")
            revocation = role["revocation_statements"]
            self.assertTrue(any("DROP OWNED BY" in item for item in revocation))
            self.assertTrue(any("DROP ROLE IF EXISTS" in item for item in revocation))
            self.assertTrue(any("{{name}}" in item and "{{password}}" in item for item in role["creation_statements"]))
        self.assertIn("cert_items", " ".join(roles["cert-order-readonly"]["creation_statements"]))
        self.assertNotIn("cert_payments", " ".join(roles["cert-order-readonly"]["creation_statements"]))
        audit = json.loads((LAB_ROOT / "vault/audit-device.json").read_text(encoding="utf-8"))
        self.assertEqual(audit["options"]["log_raw"], "false")
        self.assertEqual(audit["options"]["mode"], "0600")
        self.assertTrue(audit["options"]["hmac_accessor"])
        database_config = json.loads((LAB_ROOT / "vault/database-config-drill.json").read_text(encoding="utf-8"))
        self.assertEqual(database_config["plugin_name"], "postgresql-database-plugin")
        self.assertNotIn("pass" + "word", database_config)

    def test_consul_is_loopback_non_secret_default_deny_health_and_intentions(self) -> None:
        consul = (LAB_ROOT / "consul/consul.hcl").read_text(encoding="utf-8")
        for token in (
            'bind_addr  = "127.0.0.1"',
            'client_addr = "127.0.0.1"',
            "enable_local_script_checks = false",
            "ui_config {",
            "enabled = false",
            'default_policy = "deny"',
            "connect {",
        ):
            self.assertIn(token, consul)
        self.assertNotIn("0.0.0.0", consul)
        agent = (LAB_ROOT / "consul/agent-service.hcl").read_text(encoding="utf-8")
        for token in ('name    = "ecom-cert-probe"', 'http     = "http://127.0.0.1:8089/health/ready"', 'interval = "10s"'):
            self.assertIn(token, agent)
        kv_data = json.loads((LAB_ROOT / "consul/kv-non-secret.json").read_text(encoding="utf-8"))
        kv_text = json.dumps(kv_data["feature"]).lower()
        for forbidden in ("password", "secret", "token", "private_key"):
            self.assertNotIn(forbidden, kv_text)
        intentions = (LAB_ROOT / "consul/intentions.hcl").read_text(encoding="utf-8")
        self.assertIn('Name   = "ecom-cert-order"', intentions)
        self.assertIn('Name   = "*"', intentions)
        self.assertIn('Action = "deny"', intentions)

    def test_packer_is_pinned_immutable_hardened_checksum_verified_and_ec2_only(self) -> None:
        template = (LAB_ROOT / "packer/cert-ami.pkr.hcl").read_text(encoding="utf-8")
        for token in (
            'version = "= 1.8.4"',
            'source  = "github.com/hashicorp/amazon"',
            "base_image_checksum",
            'can(regex("^[0-9a-f]{64}$", var.consul_sha256))',
            'can(regex("^[0-9a-f]{64}$", var.boundary_sha256))',
            'can(regex("^[0-9a-f]{64}$", var.nomad_sha256))',
            "associate_public_ip_address = false",
            "encrypt_boot                = true",
            'http_tokens                 = "required"',
            'script = "install-cert-components.sh"',
            'post-processor "manifest"',
            "Never use Packer for ECS Fargate container images",
        ):
            self.assertIn(token, template)
        self.assertNotIn(":latest", template)
        self.assertNotIn("ssh_password", template)
        script = (LAB_ROOT / "packer/install-cert-components.sh").read_text(encoding="utf-8")
        for token in ("sha256sum --check --status -", "install_cert_binary consul", "install_cert_binary boundary", "install_cert_binary nomad", "systemctl disable ecom-cert-consul"):
            self.assertIn(token, script)
        module_main = (TF_ROOT / "modules/hashicorp-packer/main.tf").read_text(encoding="utf-8")
        self.assertIn('var.target_workload == "ec2"', module_main)
        self.assertIn('var.scan_result == "PASS"', module_main)
        self.assertIn("var.ami_id != var.source_ami_id", module_main)

    def test_boundary_is_operator_access_vault_brokered_env_only_and_not_app_auth(self) -> None:
        for filename in ("boundary/controller.hcl", "boundary/worker.hcl"):
            text = (LAB_ROOT / filename).read_text(encoding="utf-8")
            self.assertIn('address = "https://vault.ecom.internal:8200"', text)
            self.assertIn('token   = "env://BOUNDARY_VAULT_TOKEN"', text)
            self.assertIn("vault {", text)
            self.assertNotIn("hvs.", text)
            self.assertNotIn("0.0.0.0", text)
        controller = (LAB_ROOT / "boundary/controller.hcl").read_text(encoding="utf-8")
        self.assertIn('url = "env://BOUNDARY_DATABASE_URL"', controller)
        self.assertIn("Loopback TLS is disabled only for this local teaching drill", controller)
        targets = json.loads((LAB_ROOT / "boundary/targets.json").read_text(encoding="utf-8"))
        self.assertTrue(targets["not_application_auth"])
        self.assertTrue(targets["application_oidc_jwt_unchanged"])
        target = targets["targets"][0]
        self.assertEqual(target["session_max_seconds"], 300)
        self.assertEqual(target["credential_library"]["type"], "vault-generic")
        self.assertEqual(target["credential_library"]["vault_path"], "database/creds/cert-order-readonly")
        self.assertEqual(target["credential_library"]["vault_token_ref"], "env://BOUNDARY_VAULT_TOKEN")
        boundary_main = (TF_ROOT / "modules/boundary/main.tf").read_text(encoding="utf-8")
        self.assertIn('startswith(var.vault_addr, "https://")', boundary_main)
        boundary_outputs = (TF_ROOT / "modules/boundary/outputs.tf").read_text(encoding="utf-8")
        self.assertIn('output "application_auth_replaced"', boundary_outputs)
        self.assertIn("value       = false", boundary_outputs)

    def test_nomad_is_comparison_only_pinned_digest_and_ecs_fargate_primary(self) -> None:
        server = (LAB_ROOT / "nomad/server.hcl").read_text(encoding="utf-8")
        client = (LAB_ROOT / "nomad/client.hcl").read_text(encoding="utf-8")
        job = (LAB_ROOT / "nomad/cert-probe.nomad.hcl").read_text(encoding="utf-8")
        self.assertIn("comparison-only", server.lower())
        self.assertIn("ecs fargate remains the primary", server.lower())
        self.assertIn("comparison-only", client.lower())
        self.assertIn("acl {", server)
        self.assertIn('bind_addr  = "127.0.0.1"', server)
        self.assertIn('job "ecom-cert-probe"', job)
        self.assertIn('driver = "docker"', job)
        self.assertIn("@sha256:", job)
        self.assertNotIn(":latest", job)
        nomad_main = (TF_ROOT / "modules/nomad-lab/main.tf").read_text(encoding="utf-8")
        self.assertIn('var.primary_runtime == "ecs-fargate"', nomad_main)
        self.assertIn("var.comparison_only == true", nomad_main)
        self.assertIn("comparison-only", nomad_main)

    def test_terraform_integration_points_preserved_and_cert_lab_not_wired(self) -> None:
        integration = validate_terraform_integration()
        self.assertTrue(integration["passed"], integration["errors"])
        self.assertEqual(integration["hashicorp_vault_module"], "NOT CREATED")
        self.assertFalse((TF_ROOT / "modules/hashicorp-vault").exists())
        self.assertTrue(CLOUD_VAULT_LAB.is_file())
        cloud_vault = CLOUD_VAULT_LAB.read_text(encoding="utf-8")
        self.assertIn("modules/hashicorp-vault", cloud_vault)
        self.assertIn("Required gates before any cloud Vault apply", cloud_vault)
        aws_dev = (TF_ROOT / "environments/aws-dev/main.tf").read_text(encoding="utf-8")
        for marker in ("modules/consul", "modules/boundary", "modules/nomad-lab", "modules/hashicorp-packer", "hashicorp-certification"):
            self.assertNotIn(marker, aws_dev)
        lock_58 = (TF_ROOT / "labs/58-hashicorp-ecosystem/.terraform.lock.hcl").read_text(encoding="utf-8")
        self.assertIn('version     = "6.75.0"', lock_58)
        self.assertFalse(any((LAB_ROOT).rglob("*.tf")))

    def test_planner_is_read_only_and_lists_all_products_not_executed(self) -> None:
        plan = build_plan()
        self.assertEqual(plan["reference"], "59")
        self.assertEqual(plan["status"], "NOT EXECUTED")
        self.assertFalse(plan["execution_performed"])
        self.assertEqual(plan["warning"], STATUS_LINE)
        self.assertEqual([item["product"] for item in plan["products"]], list(PRODUCTS))
        for item in plan["products"]:
            self.assertEqual(item["status"], "NOT EXECUTED")
            self.assertTrue(item["local_only"])
            self.assertGreaterEqual(len(item["steps"]), 3)
            self.assertTrue(item["honest_limits"])
        single = build_plan("packer")
        self.assertEqual([item["product"] for item in single["products"]], ["packer"])
        completed = subprocess.run(
            [sys.executable, str(SCRIPTS / "plan_drills.py"), "--product", "vault"],
            capture_output=True, text=True, check=True, timeout=30,
        )
        self.assertIn("STATUS: LOCAL/OFFLINE COMMAND PLAN ONLY", completed.stdout)
        self.assertIn("NOT EXECUTED", completed.stdout)
        self.assertIn("vault lease revoke", completed.stdout)

    def test_validator_rejects_unsafe_lab_mutations(self) -> None:
        report = run_policy_mutation_checks()
        self.assertTrue(report["passed"], report["failed_mutations"])
        self.assertGreaterEqual(report["mutations_tested"], 20)
        self.assertEqual(report["mutations_rejected"], report["mutations_tested"])
        for item in report["results"]:
            self.assertTrue(item["rejected"], item)
            self.assertGreater(item["errors"], 0, item)

    def test_terraform_integration_rejects_unsafe_mutations_and_vault_module_creation(self) -> None:
        report = run_terraform_integration_mutation_checks()
        self.assertTrue(report["passed"], report["failed_mutations"])
        self.assertGreaterEqual(report["mutations_tested"], 6)
        self.assertEqual(report["mutations_rejected"], report["mutations_tested"])

    def test_scanner_reports_clean_workspace_without_modifying_files(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(SCRIPTS / "scan_project.py"), str(LAB_ROOT)],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("SCAN PASSED", completed.stdout)
        self.assertNotIn("FAILED", completed.stderr)


if __name__ == "__main__":
    unittest.main()
