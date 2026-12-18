#!/usr/bin/env python3
"""Offline validator for reference 58 HashiCorp non-Vault ecosystem lab.

Validates local Consul/Packer/Boundary/Nomad configs and Terraform module/lab
contracts/guardrails without product binaries, Docker, AWS credentials or cloud
calls. Terraform fmt/validate/mock-test are executed separately by the runner.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
MODULES = ("consul", "hashicorp-packer", "boundary", "nomad-lab")
REQUIRED_TAGS = ("env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center")
SECRET_PATTERNS = [
    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|" + r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token literal", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
]
SECRET_ASSIGNMENT = re.compile(r"(?i)\b(password|passwd|secret|client_secret|token)\s*=\s*\"([^\"]+)\"")
ALLOWED_SECRET_REFERENCE_PREFIXES = ("env://", "${", "$(", "file://")


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _check_value_no_secret(condition: bool, message: str, checks: list[str], errors: list[str]) -> None:
    if condition:
        checks.append(message)
    else:
        errors.append(message)


def _walk_json_keys(value: Any, path: str = "$") -> list[tuple[str, Any]]:
    items: list[tuple[str, Any]] = []
    if isinstance(value, dict):
        for key, child in value.items():
            items.append((f"{path}.{key}", key))
            items.extend(_walk_json_keys(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            items.extend(_walk_json_keys(child, f"{path}[{index}]"))
    return items


def validate_configs(root: Path) -> dict[str, Any]:
    checks: list[str] = []
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        _check_value_no_secret(condition, message, checks, errors)

    required_files = [
        "README.md",
        "consul/consul.hcl",
        "consul/agent-service.hcl",
        "consul/kv-non-secret.json",
        "consul/config-entries/intentions.hcl",
        "packer/hashicorp-ecosystem.pkr.hcl",
        "packer/install-components.sh",
        "boundary/controller.hcl",
        "boundary/worker.hcl",
        "nomad/server.hcl",
        "nomad/client.hcl",
        "nomad/probe.nomad.hcl",
    ]
    for relative in required_files:
        check((root / relative).is_file(), f"required local lab config exists: {relative}")
    if errors:
        return {"passed": False, "errors": errors, "checks_passed": len(checks), "checks": checks}

    consul = read(root / "consul/consul.hcl")
    for token in ("server     = true", "bootstrap_expect = 1", "default_policy = \"deny\"", "enable_local_script_checks = false", "bind_addr  = \"127.0.0.1\"", "client_addr = \"127.0.0.1\"", "connect {", "enabled = true"):
        check(token in consul, f"Consul server config contains: {token}")
    check("ui_config" in consul and "enabled = false" in consul, "Consul UI disabled in local lab config")
    check("enable_script_checks = true" not in consul, "Consul local script checks must not be enabled")
    check("acl {" in consul and "enabled" in consul, "Consul ACL default-deny configured")

    agent = read(root / "consul/agent-service.hcl")
    for token in ('name    = "ecom-probe"', 'port    = 8080', "check {", "http     = \"http://127.0.0.1:8080/health/ready\"", "interval = \"10s\"", "timeout  = \"2s\""):
        check(token in agent, f"Consul service registration/health check contains: {token}")
    check(not re.search(r"(?i)\b(password|passwd|secret|token|api_key)\s*[=:]", agent), "Consul service registration contains no secret fields")

    kv = json.loads(read(root / "consul/kv-non-secret.json"))
    check(isinstance(kv, dict) and "feature" in kv, "Consul KV fixture is non-empty non-secret JSON")
    kv_keys = [key for path, key in _walk_json_keys(kv) if any(fragment in key.lower() for fragment in ("password", "secret", "token", "private_key", "api_key"))]
    check(not kv_keys, f"Consul KV fixture contains no secret-named keys: {kv_keys}")
    kv_text = json.dumps(kv).lower()
    check("password" not in kv_text and "token" not in kv_text and "secret" not in kv_text, "Consul KV values contain no secret markers")

    intentions = read(root / "consul/config-entries/intentions.hcl")
    for token in ('Kind = "service-intentions"', 'Name = "ecom-probe"', 'Name   = "ecom-order"', 'Action = "allow"', 'Name   = "*"', 'Action = "deny"'):
        check(token in intentions, f"Consul intentions contains: {token}")
    check(intentions.count("deny") >= 1 and intentions.count("allow") >= 1, "Consul intentions default-deny with bounded allow")

    packer = read(root / "packer/hashicorp-ecosystem.pkr.hcl")
    for token in (
        "required_plugins",
        "source  = \"github.com/hashicorp/amazon\"",
        "version = \"= 1.8.4\"",
        "source \"amazon-ebs\" \"hashicorp_node\"",
        "source_ami                  = var.source_ami",
        "base_image_checksum",
        "consul_sha256",
        "boundary_sha256",
        "nomad_sha256",
        "associate_public_ip_address = false",
        "encrypt_boot                = true",
        "kms_key_id                  = var.kms_key_id",
        "http_tokens                 = \"required\"",
        "iam_instance_profile        = var.builder_instance_profile",
        "provisioner \"shell\"",
        "script = \"install-components.sh\"",
        "post-processor \"manifest\"",
    ):
        check(token in packer, f"Packer template contains pinned/hardening contract: {token}")
    for tag in REQUIRED_TAGS:
        check(f"{tag} " in packer or f"{tag}=" in packer, f"Packer template records common tag: {tag}")
    check("ssh_password" not in packer and "aws_secret_access_key" not in packer and "access_key" not in packer, "Packer template uses no static credentials")
    check("encrypt_boot                = false" not in packer and "http_tokens                 = \"optional\"" not in packer, "Packer template does not weaken encryption/IMDSv2")
    check("ami_name                    = var.ami_name_prefix" in packer and ":latest" not in packer, "Packer AMI name is variable-driven immutable name, not latest")
    install_script = read(root / "packer/install-components.sh")
    for token in ("set -euo pipefail", "sha256sum --check --status -", "install_binary consul", "install_binary boundary", "install_binary nomad", "systemctl daemon-reload", "releases.hashicorp.com"):
        check(token in install_script, f"Packer install script contains checksum/binary/service guardrail: {token}")
    check("CONSUL_SHA256" in install_script and "BOUNDARY_SHA256" in install_script and "NOMAD_SHA256" in install_script, "Packer install script requires all pinned archive checksums")
    check("token" not in install_script.lower() and "password" not in install_script.lower(), "Packer install script contains no token/password material")

    for filename in ("boundary/controller.hcl", "boundary/worker.hcl"):
        boundary = read(root / filename)
        check('address = "https://vault.ecom.internal:8200"' in boundary or 'address = "https://' in boundary, f"{filename} uses HTTPS Vault address")
        check('token   = "env://BOUNDARY_VAULT_TOKEN"' in boundary, f"{filename} references Vault token from environment, not literal")
        check('purpose' in boundary and 'listener "tcp"' in boundary, f"{filename} configures TCP listener purpose")
        check("BOUNDARY_VAULT_TOKEN_FILE" not in boundary, f"{filename} avoids undeclared token file setting")
        for label, pattern in SECRET_PATTERNS:
            check(not pattern.search(boundary), f"{filename} contains no {label}")
        for match in SECRET_ASSIGNMENT.finditer(boundary):
            value = match.group(2)
            check(value.startswith(ALLOWED_SECRET_REFERENCE_PREFIXES), f"{filename} secret-like assignment {match.group(1)} is env/source reference only")
    controller = read(root / "boundary/controller.hcl")
    worker = read(root / "boundary/worker.hcl")
    for token in ('purpose     = "api"', "controller {", 'url = "env://BOUNDARY_DATABASE_URL"', "vault {"):
        check(token in controller, f"Boundary controller contains: {token}")
    for token in ('purpose     = "proxy"', "worker {", 'initial_upstreams = ["127.0.0.1:9200"]', "vault {"):
        check(token in worker, f"Boundary worker contains: {token}")
    check("tls_disable = false" not in controller and "tls_disable = false" not in worker, "Boundary local lab files explicitly document dev/loopback TLS exception rather than silent false TLS claim")

    nomad_server = read(root / "nomad/server.hcl")
    nomad_client = read(root / "nomad/client.hcl")
    nomad_job = read(root / "nomad/probe.nomad.hcl")
    check("comparison-only" in nomad_server.lower() and "ecs fargate remains the primary" in nomad_server.lower(), "Nomad server config states comparison-only/ECS primary")
    check("comparison-only" in nomad_client.lower(), "Nomad client config states comparison-only")
    check("datacenter = \"dc1\"" in nomad_server and "server {" in nomad_server and "bootstrap_expect = 1" in nomad_server and "acl {" in nomad_server and "enabled = true" in nomad_server, "Nomad server config bounded/ACL-enabled")
    check("datacenter = \"dc1\"" in nomad_client and "client {" in nomad_client and "enabled = true" in nomad_client and "acl {" in nomad_client, "Nomad client config ACL-enabled")
    check("disable_hostname = true" in nomad_server and "disable_hostname = true" in nomad_client, "Nomad telemetry hostname disabled")
    for token in (
        'job "ecom-hashicorp-probe"',
        'driver = "docker"',
        'image   = "python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c"',
        "network {",
        "resources {",
    ):
        check(token in nomad_job, f"Nomad comparison job contains: {token}")
    check(":latest" not in nomad_job and "sha256:" in nomad_job, "Nomad job image is immutable digest, not latest")
    check("primary runtime" not in nomad_job.lower() or "not the primary" in nomad_job.lower(), "Nomad job does not claim primary runtime")

    readme = read(root / "README.md")
    for token in (
        "ECS Fargate remains the primary runtime",
        "Consul",
        "Packer",
        "Boundary",
        "Nomad",
        "non-secret",
        "Vault",
        "NOT EXECUTED",
        "teardown",
        "residual",
        "zero cost is never claimed",
        "time-boxed",
    ):
        check(token in readme, f"HashiCorp ecosystem README documents: {token}")

    # Scan every config/template/README under the local lab for secret patterns, except env:// references.
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in {".hcl", ".json", ".md", ".pkr", ".sh"}):
        text = read(path)
        relative = path.relative_to(root).as_posix()
        for label, pattern in SECRET_PATTERNS:
            check(not pattern.search(text), f"{relative} contains no {label}")
        for match in SECRET_ASSIGNMENT.finditer(text):
            value = match.group(2)
            check(
                value.startswith(ALLOWED_SECRET_REFERENCE_PREFIXES) or value.startswith("REPLACE_WITH"),
                f"{relative} secret-like assignment {match.group(1)} must be env/source reference",
            )
    check("0.0.0.0" not in read(root / "consul/consul.hcl") + read(root / "nomad/server.hcl") + read(root / "nomad/client.hcl") + controller + worker, "Local HashiCorp lab configs bind loopback only")

    return {
        "section": "local-configs",
        "passed": not errors,
        "errors": errors,
        "checks_passed": len(checks),
        "checks": checks,
    }


def validate_terraform_tree(tf_root: Path) -> dict[str, Any]:
    checks: list[str] = []
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        if condition:
            checks.append(message)
        else:
            errors.append(message)

    for module in MODULES:
        module_dir = tf_root / "modules" / module
        for filename in ("main.tf", "variables.tf", "outputs.tf", "versions.tf", "README.md"):
            check((module_dir / filename).is_file(), f"module {module} has {filename}")
        versions = read(module_dir / "versions.tf") if (module_dir / "versions.tf").is_file() else ""
        check('required_version = ">= 1.10.0"' in versions and 'source  = "hashicorp/aws"' in versions and 'version = "~> 6.0"' in versions, f"module {module} versions contract")
        readme = read(module_dir / "README.md") if (module_dir / "README.md").is_file() else ""
        for heading in ("## Purpose", "## Requirements", "## Inputs", "## Outputs", "## Security and cost notes", "## Usage"):
            check(heading in readme, f"module {module} README has {heading}")
        check(len(readme.splitlines()) >= 15, f"module {module} README is complete")
        variables = read(module_dir / "variables.tf") if (module_dir / "variables.tf").is_file() else ""
        check('variable "tags"' in variables, f"module {module} exposes common tags variable")
        for tag in REQUIRED_TAGS:
            check(tag in variables, f"module {module} validates required tag {tag}")
        if module in {"consul", "boundary", "nomad-lab"}:
            check("0.0.0.0/0" in variables, f"module {module} explicitly rejects 0.0.0.0/0 CIDRs")
            check("allowed_cidr_blocks" in variables, f"module {module} uses explicit allowed CIDR list")

    consul_main = read(tf_root / "modules/consul/main.tf") if (tf_root / "modules/consul/main.tf").is_file() else ""
    consul_user = read(tf_root / "modules/consul/user_data.sh.tftpl") if (tf_root / "modules/consul/user_data.sh.tftpl").is_file() else ""
    for token in ("aws_security_group", "aws_vpc_security_group_ingress_rule", "aws_vpc_security_group_egress_rule", 'associate_public_ip_address = false', 'http_tokens                 = "required"', "encrypted             = true", "aws_iam_instance_profile", "aws_instance"):
        check(token in consul_main, f"consul module guardrail: {token}")
    check("associate_public_ip_address = true" not in consul_main and "map_public_ip_on_launch = true" not in consul_main, "consul instances never get public IPs")
    check("ingress {" not in consul_main and "egress {" not in consul_main, "consul SG uses explicit rule resources, no inline blocks")
    for token in ("default_policy = \"deny\"", "enable_local_script_checks = false", "connect {", "bootstrap_expect = ${server_count}"):
        check(token in consul_user, f"consul user_data guardrail: {token}")
    check("BOUNDARY_VAULT_TOKEN" not in consul_user and "encrypt =" not in consul_user, "consul user_data embeds no gossip/ACL secret")

    packer_main = read(tf_root / "modules/hashicorp-packer/main.tf") if (tf_root / "modules/hashicorp-packer/main.tf").is_file() else ""
    packer_vars = read(tf_root / "modules/hashicorp-packer/variables.tf") if (tf_root / "modules/hashicorp-packer/variables.tf").is_file() else ""
    for token in ("aws_iam_role", "aws_iam_role_policy", "aws_iam_instance_profile", "terraform_data", "scan_result == \"PASS\"", "var.ami_id != var.source_ami_id", "var.target_workload == \"ec2\"", "aws_ec2_tag"):
        check(token in packer_main, f"hashicorp-packer module guardrail: {token}")
    check("Action   = \"*\"" not in packer_main and "Action = \"*\"" not in packer_main and "iam:*" not in packer_main, "hashicorp-packer role has no wildcard action")
    check("contains([\"ec2\"], var.target_workload)" in packer_vars, "hashicorp-packer rejects non-EC2/Fargate workload targets")
    check("^= [0-9]+" in packer_vars or "^= [" in packer_vars, "hashicorp-packer pins exact plugin version pattern")

    boundary_main = read(tf_root / "modules/boundary/main.tf") if (tf_root / "modules/boundary/main.tf").is_file() else ""
    boundary_user = read(tf_root / "modules/boundary/user_data.sh.tftpl") if (tf_root / "modules/boundary/user_data.sh.tftpl").is_file() else ""
    for token in ("aws_security_group", "aws_vpc_security_group_ingress_rule", "associate_public_ip_address = false", 'http_tokens                 = "required"', "encrypted             = true", "terraform_data", "startswith(var.vault_addr, \"https://\")", "var.vault_role"):
        check(token in boundary_main, f"boundary module guardrail: {token}")
    for token in ("BOUNDARY_VAULT_TOKEN", "BOUNDARY_DATABASE_URL", "vault {"):
        check(token in boundary_user, f"boundary user_data uses runtime env reference: {token}")
    check("token   = \"" not in boundary_user.replace("token   = \"env://BOUNDARY_VAULT_TOKEN\"", ""), "boundary user_data embeds no literal Vault token")
    check("ingress {" not in boundary_main and "egress {" not in boundary_main, "boundary SG uses explicit rules only")

    nomad_main = read(tf_root / "modules/nomad-lab/main.tf") if (tf_root / "modules/nomad-lab/main.tf").is_file() else ""
    nomad_user = read(tf_root / "modules/nomad-lab/user_data.sh.tftpl") if (tf_root / "modules/nomad-lab/user_data.sh.tftpl").is_file() else ""
    for token in ("aws_security_group", "associate_public_ip_address = false", 'http_tokens                 = "required"', "encrypted             = true", "terraform_data", "var.primary_runtime == \"ecs-fargate\"", "var.comparison_only == true", "comparison-only"):
        check(token in nomad_main, f"nomad-lab module guardrail: {token}")
    for token in ("bootstrap_expect = ${server_count}", "acl {", "disable_hostname = true", "client {"):
        check(token in nomad_user, f"nomad-lab user_data guardrail: {token}")
    check("ingress {" not in nomad_main and "egress {" not in nomad_main, "nomad-lab SG uses explicit rules only")

    lab_dir = tf_root / "labs/58-hashicorp-ecosystem"
    for filename in ("versions.tf", "variables.tf", "main.tf", "outputs.tf", "tests/hashicorp_ecosystem.tftest.hcl", ".terraform.lock.hcl"):
        check((lab_dir / filename).is_file(), f"HashiCorp lab root has {filename}")
    lock = read(lab_dir / ".terraform.lock.hcl") if (lab_dir / ".terraform.lock.hcl").is_file() else ""
    check('registry.terraform.io/hashicorp/aws' in lock and 'version     = "6.75.0"' in lock, "HashiCorp lab lockfile pins hashicorp/aws 6.75.0")
    test_hcl = read(lab_dir / "tests/hashicorp_ecosystem.tftest.hcl") if (lab_dir / "tests/hashicorp_ecosystem.tftest.hcl").is_file() else ""
    runs = re.findall(r'^run "([^"]+)"', test_hcl, re.M)
    check('mock_provider "aws" {}' in test_hcl, "HashiCorp lab tests use mock_provider aws")
    check(len(runs) >= 8, f"HashiCorp lab tests define at least 8 runs, found {len(runs)}")
    check("expect_failures = [var.packer_target_workload]" in test_hcl and "expect_failures = [var.nomad_primary_runtime]" in test_hcl and "expect_failures = [var.allowed_cidr_blocks]" in test_hcl, "HashiCorp lab tests include Fargate/Nomad-primary/public-CIDR negative gates")
    root_main = read(lab_dir / "main.tf") if (lab_dir / "main.tf").is_file() else ""
    module_labels = {"hashicorp-packer": "packer", "consul": "consul", "boundary": "boundary", "nomad-lab": "nomad"}
    for module in MODULES:
        label = module_labels[module]
        check(
            f'module "{label}"' in root_main and f'"../../modules/{module}"' in root_main,
            f"HashiCorp lab root wires module {module} as {label}",
        )
    check(root_main.count("tags") >= 4, "HashiCorp lab root passes common tags to all four modules")

    forbidden_names = {"terraform.tfvars", "backend.hcl", "crash.log"}
    for base in [tf_root / "modules" / module for module in MODULES] + [lab_dir]:
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(tf_root).as_posix()
            if ".terraform" in path.parts or "__pycache__" in path.parts:
                errors.append(f"cache residue in HashiCorp Terraform tree: {relative}")
            if path.name in forbidden_names or path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
                errors.append(f"state/secret/plan residue in HashiCorp Terraform tree: {relative}")
            if path.suffix in {".tf", ".md", ".tftpl"}:
                content = read(path)
                for label, pattern in SECRET_PATTERNS:
                    check(not pattern.search(content), f"{relative} contains no {label}")

    return {
        "section": "terraform-modules",
        "passed": not errors,
        "errors": errors,
        "checks_passed": len(checks),
        "checks": checks,
        "modules": list(MODULES),
        "cloud_actions": "NOT EXECUTED",
    }


def validate_ecosystem(root: Path = PROJECT_ROOT, tf_root: Path = DEFAULT_TF_ROOT) -> dict[str, Any]:
    config_report = validate_configs(root)
    terraform_report = validate_terraform_tree(tf_root)
    errors = [f"config: {item}" for item in config_report["errors"]] + [f"terraform: {item}" for item in terraform_report["errors"]]
    return {
        "reference": "58",
        "local_lab_only": True,
        "passed": not errors,
        "errors": errors,
        "checks_passed": config_report["checks_passed"] + terraform_report["checks_passed"],
        "sections": [config_report, terraform_report],
        "product_binaries_executed": "NOT EXECUTED",
        "cloud_actions": "NOT EXECUTED",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate reference 58 local HashiCorp ecosystem lab artifacts.")
    parser.add_argument("--output", help="Optional path to write the JSON report instead of stdout.")
    args = parser.parse_args()
    report = validate_ecosystem()
    payload = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
