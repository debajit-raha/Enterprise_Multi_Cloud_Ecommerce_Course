#!/usr/bin/env python3
"""Offline validator for reference 59 HashiCorp certification hands-on path.

Validates local Vault/Consul/Packer/Boundary/Nomad drill configs, catalog,
drill JSON plans and Terraform module integration contracts without Docker,
HashiCorp product binaries, Packer builds, AWS credentials or cloud calls.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
CLOUD_VAULT_LAB = WORKSPACE_ROOT / "04_APPLICATION" / "ecommerce-platform" / "platform" / "vault" / "CLOUD_VAULT_LAB.md"
PRODUCTS = ("vault", "consul", "packer", "boundary", "nomad")
INTEGRATION_MODULES = ("consul", "hashicorp-packer", "boundary", "nomad-lab")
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
FORBIDDEN_DRILL_COMMANDS = (
    "terraform apply",
    "terraform destroy",
    "aws ",
    "az ",
    "gcloud ",
    "packer build",
    "docker push",
    "kubectl ",
    ":latest",
    "--privileged",
    "ssh_password",
    "host.docker.internal",
)
REQUIRED_OFFICIAL_URLS = (
    "https://developer.hashicorp.com/certifications",
    "https://developer.hashicorp.com/vault/docs",
    "https://developer.hashicorp.com/consul/docs",
    "https://developer.hashicorp.com/packer/docs",
    "https://developer.hashicorp.com/boundary/docs",
    "https://developer.hashicorp.com/nomad/docs",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _walk_json_keys(value: Any, path: str = "$") -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    if isinstance(value, dict):
        for key, child in value.items():
            items.append((f"{path}.{key}", str(key)))
            items.extend(_walk_json_keys(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            items.extend(_walk_json_keys(child, f"{path}[{index}]"))
    return items


def _duration_minutes(value: str) -> int | None:
    match = re.fullmatch(r"(\d+)([smh])", value.strip())
    if not match:
        return None
    amount = int(match.group(1))
    unit = match.group(2)
    if unit == "s":
        return amount // 60
    if unit == "m":
        return amount
    return amount * 60


def validate_catalog_and_drills(root: Path = PROJECT_ROOT) -> dict[str, Any]:
    checks: list[str] = []
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        if condition:
            checks.append(message)
        else:
            errors.append(message)

    required_files = [
        "README.md",
        "catalog/certification-map.json",
        "vault/policies/order-service-readonly.hcl",
        "vault/policies/payment-service-isolated.hcl",
        "vault/database-config-drill.json",
        "vault/database-roles.json",
        "vault/audit-device.json",
        "consul/consul.hcl",
        "consul/agent-service.hcl",
        "consul/kv-non-secret.json",
        "consul/intentions.hcl",
        "packer/cert-ami.pkr.hcl",
        "packer/install-cert-components.sh",
        "boundary/controller.hcl",
        "boundary/worker.hcl",
        "boundary/targets.json",
        "nomad/server.hcl",
        "nomad/client.hcl",
        "nomad/cert-probe.nomad.hcl",
        "drills/vault.json",
        "drills/consul.json",
        "drills/packer.json",
        "drills/boundary.json",
        "drills/nomad.json",
    ]
    for relative in required_files:
        check((root / relative).is_file(), f"required local certification file exists: {relative}")
    if errors:
        return {"section": "configs-and-drills", "passed": False, "errors": errors, "checks_passed": len(checks), "checks": checks}

    def load_json(relative: str) -> Any:
        try:
            return json.loads(read(root / relative))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{relative}: invalid JSON: {error}")
            return {}

    catalog = load_json("catalog/certification-map.json")
    check(catalog.get("reference") == "59", "certification map is reference 59")
    check(catalog.get("status") == "LOCAL_OFFLINE_HANDS_ON_PATH_ONLY", "certification map local-offline status")
    official = catalog.get("official_source_verification", {})
    check(isinstance(official, dict), "official_source_verification object exists")
    if isinstance(official, dict):
        check(official.get("required_before_study_or_lab") is True, "official-source verification required before study or lab")
        check(official.get("status") == "NOT EXECUTED", "official-source verification status NOT EXECUTED")
        check(official.get("exam_versions_claimed") is False, "no exam versions claimed")
        note = str(official.get("note", "")).lower()
        check("official" in note and ("verify" in note or "verified" in note or "verification" in note) and "question dump" in note and "outcome" in note, "official-source note disclaims exam version and outcome")
        urls = official.get("official_urls", [])
        check(isinstance(urls, list) and all(url in urls for url in REQUIRED_OFFICIAL_URLS), "official certification/product URLs recorded")
    decision = catalog.get("runtime_decision", {})
    check(isinstance(decision, dict), "runtime_decision object exists")
    if isinstance(decision, dict):
        check(decision.get("primary_runtime") == "ecs-fargate", "ECS Fargate remains primary runtime")
        check("reference 43" in str(decision.get("vault_secret_manager", "")), "Vault reference 43 remains secret manager")
        check("non-secret" in str(decision.get("consul_kv", "")).lower(), "Consul KV is non-secret only")
        packer_scope = str(decision.get("packer_scope", "")).lower()
        check("ec2" in packer_scope and "never" in packer_scope and "fargate" in packer_scope, "Packer scope EC2-only and never Fargate images")
        boundary_scope = str(decision.get("boundary_scope", "")).lower()
        check("operator access" in boundary_scope and "never" in boundary_scope and "oidc" in boundary_scope and "jwt" in boundary_scope, "Boundary operator access only never OIDC/JWT app auth")
        nomad_scope = str(decision.get("nomad_scope", "")).lower()
        check("comparison-only" in nomad_scope and "adr" in nomad_scope, "Nomad comparison-only and new ADR required")
        check(decision.get("aws_cloud_actions") == "NOT EXECUTED", "AWS cloud actions NOT EXECUTED")
    forbidden_claims = " ".join(str(item).lower() for item in catalog.get("forbidden_claims", []))
    for token in ("exam version verified", "exam pass guaranteed", "product binaries executed", "docker drills executed", "packer build", "cloud resource created", "zero cost", "feature parity", "cross-cloud equivalence", "vault replaced", "boundary replaces oidc", "nomad is primary runtime"):
        check(token in forbidden_claims, f"certification map forbids claim: {token}")
    products = catalog.get("products", {})
    check(isinstance(products, dict) and set(PRODUCTS) <= set(products), "certification map covers Vault/Consul/Packer/Boundary/Nomad")
    if isinstance(products, dict):
        for product in PRODUCTS:
            entry = products.get(product, {})
            check(isinstance(entry, dict) and len(entry.get("required_practice_domains", [])) >= 4, f"catalog {product} has practice domains")
            check(isinstance(entry, dict) and len(entry.get("configs", [])) >= 1, f"catalog {product} lists local configs")
            for relative in entry.get("configs", []) if isinstance(entry, dict) else []:
                check((root / relative).is_file(), f"catalog {product} config exists: {relative}")
            check(isinstance(entry, dict) and entry.get("drill") == f"drills/{product}.json", f"catalog {product} drill path")
            integration = str(entry.get("terraform_integration", "")) if isinstance(entry, dict) else ""
            check(bool(integration), f"catalog {product} records Terraform integration boundary")
            if product == "vault":
                lowered = integration.lower()
                check("hashicorp-vault" in lowered and "not created" in lowered and "reference 43" in lowered and "approval" in lowered, "Vault module future/approval-gated boundary recorded")
            else:
                module = "hashicorp-packer" if product == "packer" else ("nomad-lab" if product == "nomad" else product)
                check(f"modules/{module}" in integration, f"catalog {product} integration names modules/{module}")

    product_tokens = {
        "vault": (
            "vault status", "vault audit enable", "vault kv put", "vault kv get", "vault policy write",
            "vault token create", "vault secrets enable database", "database/creds/cert-order-readonly",
            "vault lease renew", "vault lease revoke", "vault token revoke", "hashicorp/vault@sha256:",
            "secret/ecom/cert/payment/config", "Secrets Engines", "Policies", "Leases", "Tokens", "Audit",
            "seal/unseal", "NOT EXECUTED",
        ),
        "consul": (
            "consul services register", "health/service/ecom-cert-probe", "consul kv put", "consul acl bootstrap",
            "consul acl policy create", "consul intention check", "consul connect envoy", "403", "non-secret",
            "Services -> ecom-cert-probe", "Key/Value", "Access Controls", "Intentions", "NOT EXECUTED",
        ),
        "packer": (
            "packer inspect", "packer fmt -check", "packer validate", "packer version", "= 1.8.4",
            "sha256sum --check --status", "scan", "Fargate", "NOT EXECUTED",
        ),
        "boundary": (
            "boundary health", "boundary targets create", "boundary credential-libraries create vault-generic",
            "database/creds/cert-order-readonly", "boundary targets authorize-session", "boundary sessions read",
            "boundary sessions cancel", "OIDC", "JWT", "Targets", "Sessions", "Credential Stores", "NOT EXECUTED",
        ),
        "nomad": (
            "nomad status", "nomad job run", "nomad job status", "nomad alloc status", "nomad job stop -purge",
            "nomad acl token delete", "comparison-only", "ECS Fargate remains", "Jobs", "Allocations",
            "ACL Tokens", "NOT EXECUTED",
        ),
    }

    for product in PRODUCTS:
        relative = f"drills/{product}.json"
        drill = load_json(relative)
        text = read(root / relative)
        lowered = text.lower()
        check(drill.get("product") == product, f"drill {product} product identifier")
        check(drill.get("reference") == "59", f"drill {product} reference 59")
        check(drill.get("status") == "NOT EXECUTED" and drill.get("local_only") is True, f"drill {product} explicit NOT EXECUTED local-only status")
        check(str(drill.get("official_exam_version", "")).startswith("VERIFY_OFFICIAL_HASHICORP_SOURCE"), f"drill {product} official exam version verification marker")
        box = drill.get("time_box_minutes")
        check(isinstance(box, int) and 10 <= box <= 120, f"drill {product} has bounded time-box")
        check(isinstance(drill.get("title"), str) and len(drill.get("title", "")) >= 20, f"drill {product} has title")
        check(len(drill.get("prerequisites", [])) >= 3, f"drill {product} has prerequisites")
        check(len(drill.get("domains", [])) >= 5, f"drill {product} has practice domains")
        steps = drill.get("steps", [])
        check(isinstance(steps, list) and len(steps) >= 3, f"drill {product} has at least 3 hands-on steps")
        negative = drill.get("negative_drills", [])
        check(isinstance(negative, list) and len(negative) >= 2, f"drill {product} has at least 2 negative/failure drills")
        for group_name, group in (("step", steps), ("negative drill", negative)):
            for index, item in enumerate(group if isinstance(group, list) else [], start=1):
                check(isinstance(item, dict) and bool(item.get("id")), f"drill {product} {group_name} {index} has id")
                check(isinstance(item, dict) and bool(item.get("goal")), f"drill {product} {group_name} {index} has goal")
                commands = item.get("commands", []) if isinstance(item, dict) else []
                check(isinstance(commands, list) and len(commands) >= 1, f"drill {product} {group_name} {index} has commands")
                check(isinstance(item, dict) and bool(item.get("expected")), f"drill {product} {group_name} {index} has expected result")
                for command in commands if isinstance(commands, list) else []:
                    check(isinstance(command, str) and bool(command.strip()), f"drill {product} {group_name} {index} command string")
                    if not isinstance(command, str):
                        continue
                    for forbidden in FORBIDDEN_DRILL_COMMANDS:
                        check(forbidden.lower() not in command.lower(), f"drill {product} avoids forbidden command token {forbidden.strip()}: {item.get('id') if isinstance(item, dict) else index}")
                    if "docker run" in command:
                        check("127.0.0.1:" in command, f"drill {product} docker run binds loopback only")
                    if "0.0.0.0" in command:
                        check(
                            "VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200" in command and "-p 127.0.0.1:18200:8200" in command,
                            f"drill {product} only allows container-internal Vault dev listen address behind loopback publish",
                        )
        teardown = drill.get("revocation_and_teardown", [])
        check(isinstance(teardown, list) and len(teardown) >= 1, f"drill {product} has revocation and teardown step")
        teardown_commands = " ".join(
            command
            for item in teardown if isinstance(item, dict)
            for command in item.get("commands", []) if isinstance(command, str)
        )
        if product == "packer":
            check("rm -rf" in teardown_commands and "ecom-cert-packer" in teardown_commands, f"drill {product} teardown removes local static drill temp files")
        else:
            check("docker rm -f" in teardown_commands, f"drill {product} teardown removes local container")
        check("unset " in teardown_commands, f"drill {product} teardown unsets runtime references")
        residual = drill.get("residual_checks", [])
        residual_text = " ".join(residual) if isinstance(residual, list) else ""
        check(isinstance(residual, list) and len(residual) >= 4, f"drill {product} has residual checks")
        check("docker ps" in residual_text, f"drill {product} residual checks container removal")
        check("No cloud resource" in residual_text or "no cloud resource" in residual_text.lower(), f"drill {product} residual states no cloud resource created")
        navigation = drill.get("ui_cli_navigation", [])
        check(isinstance(navigation, list) and len(navigation) >= 3, f"drill {product} has CLI/UI click navigation")
        honest = drill.get("honest_limits", [])
        check(isinstance(honest, list) and len(honest) >= 3, f"drill {product} states honest limits")
        check(any("NOT EXECUTED" in str(item) for item in honest), f"drill {product} honest limits restate NOT EXECUTED")
        for token in product_tokens[product]:
            check(token in text, f"drill {product} covers required detail: {token}")
        for label, pattern in SECRET_PATTERNS:
            check(not pattern.search(text), f"drill {product} contains no {label}")
        check("exam pass guaranteed" not in lowered and "feature parity" not in lowered.replace("feature-parity", ""), f"drill {product} avoids forbidden positive claims")

    order_policy = read(root / "vault/policies/order-service-readonly.hcl")
    payment_policy = read(root / "vault/policies/payment-service-isolated.hcl")
    for label, policy in (("order", order_policy), ("payment", payment_policy)):
        check('path "*"' not in policy, f"{label} Vault policy has no wildcard path")
        check('capabilities = ["*"]' not in policy and "sudo" not in policy.lower(), f"{label} Vault policy has no admin/sudo capability")
        check("secret/data/ecom/cert/" in policy, f"{label} Vault policy targets cert path")
    for token in (
        'path "secret/data/ecom/cert/order/config"',
        'capabilities = ["read"]',
        'path "secret/metadata/ecom/cert/order/config"',
        'path "database/creds/cert-order-readonly"',
        'path "secret/data/ecom/cert/payment/*"',
        'capabilities = ["deny"]',
    ):
        check(token in order_policy, f"order policy least-privilege token: {token}")
    order_code = "\n".join(line for line in order_policy.splitlines() if not line.strip().startswith("#"))
    check("payment-service" not in order_code, "order policy grants no payment service path")
    for token in (
        'path "secret/data/ecom/cert/payment/config"',
        'capabilities = ["read"]',
        'path "secret/metadata/ecom/cert/payment/config"',
        'path "database/creds/cert-payment-owner"',
        'path "secret/data/ecom/cert/order/*"',
        'path "database/creds/cert-order-readonly"',
        'capabilities = ["deny"]',
    ):
        check(token in payment_policy, f"payment policy isolation token: {token}")
    check(not re.search(r'path\s+"[^"]*payment[^"]*"\s*\{[^}]*"read"', order_policy), "order policy never grants read on payment path")
    check(not re.search(r'path\s+"[^"]*order[^"]*"\s*\{[^}]*"read"', payment_policy), "payment policy never grants read on order path")

    database_config = load_json("vault/database-config-drill.json")
    check(database_config.get("name") == "cert-postgres", "database config name cert-postgres")
    check(database_config.get("plugin_name") == "postgresql-database-plugin", "database plugin postgresql-database-plugin")
    check(set(database_config.get("allowed_roles", [])) == {"cert-order-readonly", "cert-payment-owner"}, "database config allowed roles bounded")
    url = str(database_config.get("connection_url", ""))
    check("postgresql://{{username}}:{{password}}@cert-postgres:5432/cert_lab" in url and "sslmode=disable" in url, "database URL uses the pinned container DNS alias on the disposable lab network with documented teaching TLS exception")
    check(database_config.get("verify_connection") is True, "database config verifies connection")
    check("password" not in database_config, "database config embeds no password key")
    check("synthetic local drill" in str(database_config.get("notes", "")).lower(), "database config notes synthetic local drill only")

    database_roles = load_json("vault/database-roles.json")
    roles = database_roles.get("roles", {})
    check(set(roles) == {"cert-order-readonly", "cert-payment-owner"}, "database roles exactly cert order/payment roles")
    if isinstance(roles, dict):
        for role_name in ("cert-order-readonly", "cert-payment-owner"):
            role = roles.get(role_name, {})
            default_minutes = _duration_minutes(str(role.get("default_ttl", "")))
            max_minutes = _duration_minutes(str(role.get("max_ttl", "")))
            check(default_minutes is not None and default_minutes <= 5, f"database role {role_name} default TTL bounded <=5m")
            check(max_minutes is not None and max_minutes <= 15, f"database role {role_name} max TTL bounded <=15m")
            check(default_minutes is not None and max_minutes is not None and default_minutes <= max_minutes, f"database role {role_name} default <= max TTL")
            check(role.get("db_name") == "cert-postgres", f"database role {role_name} uses cert-postgres")
            creation = " ".join(role.get("creation_statements", []))
            check("{{name}}" in creation and "{{password}}" in creation and "{{expiration}}" in creation, f"database role {role_name} uses Vault placeholders")
            revocation = " ".join(role.get("revocation_statements", []))
            check("DROP OWNED BY" in revocation and "DROP ROLE IF EXISTS" in revocation, f"database role {role_name} revokes owned privileges before dropping the role")
            for privilege in ("SUPERUSER", "CREATEDB", "CREATEROLE", "BYPASSRLS", "ALL PRIVILEGES"):
                check(privilege not in creation.upper(), f"database role {role_name} avoids excessive privilege {privilege}")
    order_creation = " ".join(roles.get("cert-order-readonly", {}).get("creation_statements", [])) if isinstance(roles, dict) else ""
    payment_creation = " ".join(roles.get("cert-payment-owner", {}).get("creation_statements", [])) if isinstance(roles, dict) else ""
    check("cert_items" in order_creation and "cert_payments" not in order_creation, "order DB role reads only cert_items")
    check("cert_payments" in payment_creation and "cert_items" not in payment_creation, "payment DB role touches only cert_payments")

    audit = load_json("vault/audit-device.json")
    check(audit.get("type") == "file" and audit.get("path") == "cert-file", "Vault file audit device type/path")
    options = audit.get("options", {})
    check(options.get("log_raw") == "false", "Vault audit log_raw is false")
    check(options.get("hmac_accessor") == "true", "Vault audit hmac_accessor true")
    check(options.get("file_path") == "/tmp/ecom-cert-vault-audit.log", "Vault audit log local temporary path")
    check(options.get("mode") == "0600", "Vault audit log mode 0600")
    check("remove local audit logs during teardown" in str(audit.get("notes", "")).lower(), "Vault audit notes teardown removal")

    consul = read(root / "consul/consul.hcl")
    for token in (
        'datacenter = "dc1"',
        'node_name  = "ecom-cert-consul-1"',
        "server     = true",
        "bootstrap_expect = 1",
        'bind_addr  = "127.0.0.1"',
        'client_addr = "127.0.0.1"',
        "enable_local_script_checks = false",
        "ui_config {",
        "enabled = false",
        'default_policy = "deny"',
        "connect {",
        "enabled = true",
        "ports {",
    ):
        check(token in consul, f"Consul server config contains: {token}")
    check("0.0.0.0" not in consul, "Consul config never binds all interfaces")
    check("enable_script_checks = true" not in consul, "Consul local script checks not enabled")
    agent = read(root / "consul/agent-service.hcl")
    for token in (
        'name    = "ecom-cert-probe"',
        "port    = 8089",
        'tags    = ["cert-drill", "synthetic", "non-secret"]',
        "check {",
        'http     = "http://127.0.0.1:8089/health/ready"',
        'interval = "10s"',
        'timeout  = "2s"',
    ):
        check(token in agent, f"Consul service/health check contains: {token}")
    check(not re.search(r"(?i)\b(password|passwd|secret|token|api_key)\s*[=:]", agent), "Consul service registration contains no secret fields")
    kv = load_json("consul/kv-non-secret.json")
    check(isinstance(kv, dict) and "ecom-cert-order" in kv.get("feature", {}), "Consul KV fixture contains ecom-cert-order non-secret feature")
    check(kv.get("non_secret_only") is True, "Consul KV fixture marks non_secret_only")
    feature = kv.get("feature", {}) if isinstance(kv, dict) else {}
    kv_keys = [key for _, key in _walk_json_keys(feature) if any(fragment in key.lower() for fragment in ("password", "secret", "token", "private_key", "api_key", "connection"))]
    check(not kv_keys, f"Consul KV feature data contains no secret-named keys: {kv_keys}")
    kv_text = json.dumps(feature).lower()
    for forbidden in ("password", "secret", "token", "private_key", "connection_string"):
        check(forbidden not in kv_text, f"Consul KV feature data contains no {forbidden} marker")
    kv_notes = str(kv.get("notes", "")).lower() if isinstance(kv, dict) else ""
    check("never place credentials" in kv_notes and "use vault reference 43" in kv_notes, "Consul KV notes forbid secrets and point to Vault reference 43")
    intentions = read(root / "consul/intentions.hcl")
    for token in (
        'Kind = "service-intentions"',
        'Name = "ecom-cert-probe"',
        'Name   = "ecom-cert-order"',
        'Action = "allow"',
        'Name   = "*"',
        'Action = "deny"',
    ):
        check(token in intentions, f"Consul intentions contains: {token}")

    packer = read(root / "packer/cert-ami.pkr.hcl")
    for token in (
        "required_plugins",
        'source  = "github.com/hashicorp/amazon"',
        'version = "= 1.8.4"',
        'source "amazon-ebs" "cert_node"',
        "source_ami                  = var.source_ami",
        "base_image_checksum",
        'can(regex("^sha256:[0-9a-f]{64}$", var.base_image_checksum))',
        'can(regex("^[0-9a-f]{64}$", var.consul_sha256))',
        'can(regex("^[0-9a-f]{64}$", var.boundary_sha256))',
        'can(regex("^[0-9a-f]{64}$", var.nomad_sha256))',
        "associate_public_ip_address = false",
        "encrypt_boot                = true",
        "kms_key_id                  = var.kms_key_id",
        'http_tokens                 = "required"',
        "iam_instance_profile        = var.builder_instance_profile",
        'provisioner "shell"',
        'script = "install-cert-components.sh"',
        'post-processor "manifest"',
        'output = "packer-manifest.json"',
        "Never use Packer for ECS Fargate container images",
    ):
        check(token in packer, f"Packer template contains pinned/hardening contract: {token}")
    for tag in REQUIRED_TAGS:
        check(f"{tag} " in packer or f"{tag}=" in packer, f"Packer template records common tag: {tag}")
    for forbidden in ("ssh_password", "aws_secret_access_key", "access_key", ":latest", "associate_public_ip_address = true", 'http_tokens                 = "optional"', "encrypt_boot                = false"):
        check(forbidden not in packer, f"Packer template avoids forbidden token: {forbidden}")
    installer = read(root / "packer/install-cert-components.sh")
    for token in (
        "set -euo pipefail",
        "sha256sum --check --status -",
        "install_cert_binary consul",
        "install_cert_binary boundary",
        "install_cert_binary nomad",
        "systemctl daemon-reload",
        "systemctl disable ecom-cert-consul",
        "releases.hashicorp.com",
        "No credentials or runtime configuration values belong in this script",
    ):
        check(token in installer, f"Packer installer contains checksum/binary/unit guardrail: {token}")
    check("CONSUL_SHA256" in installer and "BOUNDARY_SHA256" in installer and "NOMAD_SHA256" in installer, "Packer installer requires all pinned archive checksums")
    check("token" not in installer.lower() and "password" not in installer.lower(), "Packer installer contains no token/password material")

    controller = read(root / "boundary/controller.hcl")
    worker = read(root / "boundary/worker.hcl")
    for filename, text in (("controller.hcl", controller), ("worker.hcl", worker)):
        check('address = "https://vault.ecom.internal:8200"' in text, f"Boundary {filename} uses HTTPS Vault address")
        check('token   = "env://BOUNDARY_VAULT_TOKEN"' in text, f"Boundary {filename} references Vault token from env only")
        check("vault {" in text and 'listener "tcp"' in text, f"Boundary {filename} configures Vault and TCP listener")
        check("0.0.0.0" not in text, f"Boundary {filename} loopback only")
        replacement = text.replace('token   = "env://BOUNDARY_VAULT_TOKEN"', "")
        check('token   = "' not in replacement and 'token = "' not in replacement, f"Boundary {filename} has no literal token")
        for label, pattern in SECRET_PATTERNS:
            check(not pattern.search(text), f"Boundary {filename} contains no {label}")
        for match in SECRET_ASSIGNMENT.finditer(text):
            check(match.group(2).startswith(ALLOWED_SECRET_REFERENCE_PREFIXES), f"Boundary {filename} secret-like assignment is env reference only")
    for token in ('purpose     = "api"', "controller {", 'url = "env://BOUNDARY_DATABASE_URL"'):
        check(token in controller, f"Boundary controller contains: {token}")
    for token in ('purpose     = "proxy"', "worker {", 'initial_upstreams = ["127.0.0.1:9210"]'):
        check(token in worker, f"Boundary worker contains: {token}")
    check("tls_disable = true" in controller and "Loopback TLS is disabled only for this local teaching drill" in controller, "Boundary loopback TLS exception documented")

    targets = load_json("boundary/targets.json")
    target_list = targets.get("targets", [])
    check(targets.get("not_application_auth") is True, "Boundary targets explicitly not application auth")
    check(targets.get("application_oidc_jwt_unchanged") is True, "Boundary targets keep application OIDC/JWT unchanged")
    check(isinstance(target_list, list) and len(target_list) == 1, "Boundary targets defines one synthetic target")
    if isinstance(target_list, list) and target_list:
        target = target_list[0]
        check(target.get("name") == "cert-order-db-operator-target", "Boundary target name")
        check(target.get("type") == "tcp" and target.get("address") == "127.0.0.1", "Boundary target loopback TCP only")
        check(target.get("default_port") == 2222, "Boundary target bounded synthetic port")
        session_max = target.get("session_max_seconds")
        check(isinstance(session_max, int) and 1 <= session_max <= 600, "Boundary target session max bounded <=600s")
        library = target.get("credential_library", {})
        check(isinstance(library, dict) and library.get("type") == "vault-generic", "Boundary credential library vault-generic")
        check(library.get("vault_path") == "database/creds/cert-order-readonly", "Boundary brokers cert order dynamic database credentials")
        check(library.get("vault_address") == "https://vault.ecom.internal:8200", "Boundary credential library uses HTTPS Vault")
        check(library.get("vault_token_ref") == "env://BOUNDARY_VAULT_TOKEN", "Boundary credential library token is env reference")
        check("local operator-access drill" in str(target.get("description", "")).lower(), "Boundary target notes local operator-access drill only")

    nomad_server = read(root / "nomad/server.hcl")
    nomad_client = read(root / "nomad/client.hcl")
    nomad_job = read(root / "nomad/cert-probe.nomad.hcl")
    check("comparison-only" in nomad_server.lower(), "Nomad server states comparison-only")
    check("ecs fargate remains the primary" in nomad_server.lower(), "Nomad server states ECS Fargate remains primary")
    check("comparison-only" in nomad_client.lower(), "Nomad client states comparison-only")
    check('datacenter = "dc1"' in nomad_server and "server {" in nomad_server and "bootstrap_expect = 1" in nomad_server, "Nomad server bounded single server")
    check('bind_addr  = "127.0.0.1"' in nomad_server and 'bind_addr  = "127.0.0.1"' in nomad_client, "Nomad agents bind loopback")
    check("acl {" in nomad_server and "acl {" in nomad_client, "Nomad server/client enable ACL blocks")
    check("disable_hostname = true" in nomad_server and "disable_hostname = true" in nomad_client, "Nomad telemetry hostname disabled")
    check("client {" in nomad_client, "Nomad client block configured")
    check("0.0.0.0" not in nomad_server + nomad_client, "Nomad configs loopback only")
    for token in (
        'job "ecom-cert-probe"',
        'type        = "service"',
        'driver = "docker"',
        'image   = "python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c"',
        "network {",
        "resources {",
        "Not the primary runtime",
    ):
        check(token in nomad_job, f"Nomad comparison job contains: {token}")
    check(":latest" not in nomad_job and "@sha256:" in nomad_job, "Nomad job image is pinned digest not latest")

    readme = read(root / "README.md")
    for token in (
        "ECS Fargate remains the primary runtime",
        "Vault remains the only secret manager",
        "Consul KV holds non-secret",
        "never used for ECS Fargate container images",
        "never replaces OIDC/JWT application authentication",
        "Nomad is a comparison-only lab",
        "requires a new ADR",
        "Official exam versions must be verified",
        "VERIFY_OFFICIAL_HASHICORP_SOURCE_BEFORE_STUDY",
        "reference `43`",
        "reference `58`",
        "HC-01",
        "HC-03",
        "NOT EXECUTED",
        "time-boxed",
        "teardown",
        "residual",
        "billing lag",
        "zero cost is never claimed",
        "feature parity",
        "cross-cloud equivalence",
        "PQC",
        "managed HCP",
        "modules/hashicorp-vault",
        "modules/consul",
        "modules/hashicorp-packer",
        "modules/boundary",
        "modules/nomad-lab",
    ):
        check(token in readme, f"certification README documents: {token}")

    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in {".hcl", ".json", ".md", ".pkr", ".sh"}):
        if "scripts" in path.relative_to(root).parts or "tests" in path.relative_to(root).parts:
            continue
        text = read(path)
        relative = path.relative_to(root).as_posix()
        for label, pattern in SECRET_PATTERNS:
            check(not pattern.search(text), f"{relative} contains no {label}")
        for match in SECRET_ASSIGNMENT.finditer(text):
            value = match.group(2)
            check(value.startswith(ALLOWED_SECRET_REFERENCE_PREFIXES) or value.startswith("$"), f"{relative} secret-like assignment {match.group(1)} is env/source reference only")
    combined_configs = consul + nomad_server + nomad_client + controller + worker
    check("0.0.0.0" not in combined_configs, "All local certification configs avoid 0.0.0.0")

    return {
        "section": "configs-and-drills",
        "passed": not errors,
        "errors": errors,
        "checks_passed": len(checks),
        "checks": checks,
    }


def validate_terraform_integration(tf_root: Path = DEFAULT_TF_ROOT, cloud_vault_lab: Path = CLOUD_VAULT_LAB) -> dict[str, Any]:
    checks: list[str] = []
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        if condition:
            checks.append(message)
        else:
            errors.append(message)

    for module in INTEGRATION_MODULES:
        module_dir = tf_root / "modules" / module
        for filename in ("main.tf", "variables.tf", "outputs.tf", "versions.tf", "README.md"):
            check((module_dir / filename).is_file(), f"integration module {module} has {filename}")
        versions = read(module_dir / "versions.tf") if (module_dir / "versions.tf").is_file() else ""
        check('required_version = ">= 1.10.0"' in versions and 'source  = "hashicorp/aws"' in versions and 'version = "~> 6.0"' in versions, f"integration module {module} version contract")
        variables = read(module_dir / "variables.tf") if (module_dir / "variables.tf").is_file() else ""
        for tag in REQUIRED_TAGS:
            check(tag in variables, f"integration module {module} validates tag {tag}")
        readme = read(module_dir / "README.md") if (module_dir / "README.md").is_file() else ""
        for token in ("NOT EXECUTED", "zero cost", "teardown", "residual", "expiry"):
            check(token in readme, f"integration module {module} README documents {token}")

    consul_main = read(tf_root / "modules/consul/main.tf") if (tf_root / "modules/consul/main.tf").is_file() else ""
    consul_vars = read(tf_root / "modules/consul/variables.tf") if (tf_root / "modules/consul/variables.tf").is_file() else ""
    consul_user = read(tf_root / "modules/consul/user_data.sh.tftpl") if (tf_root / "modules/consul/user_data.sh.tftpl").is_file() else ""
    for token in ("associate_public_ip_address = false", 'http_tokens                 = "required"', "encrypted             = true", "aws_vpc_security_group_ingress_rule", "aws_security_group"):
        check(token in consul_main, f"consul integration guardrail: {token}")
    check("associate_public_ip_address = true" not in consul_main and "ingress {" not in consul_main and "egress {" not in consul_main, "consul integration stays private with explicit SG rules")
    check("allowed_cidr_blocks" in consul_vars and "0.0.0.0/0" in consul_vars, "consul module rejects public CIDRs")
    for token in ('default_policy = "deny"', "enable_local_script_checks = false", "connect {", "bootstrap_expect = ${server_count}"):
        check(token in consul_user, f"consul user_data integration guardrail: {token}")

    packer_main = read(tf_root / "modules/hashicorp-packer/main.tf") if (tf_root / "modules/hashicorp-packer/main.tf").is_file() else ""
    packer_vars = read(tf_root / "modules/hashicorp-packer/variables.tf") if (tf_root / "modules/hashicorp-packer/variables.tf").is_file() else ""
    for token in ("aws_iam_role", "aws_iam_instance_profile", "terraform_data", 'var.scan_result == "PASS"', "var.ami_id != var.source_ami_id", 'var.target_workload == "ec2"', "aws_ec2_tag"):
        check(token in packer_main, f"hashicorp-packer integration guardrail: {token}")
    check("Action   = \"*\"" not in packer_main and "Action = \"*\"" not in packer_main and "iam:*" not in packer_main, "hashicorp-packer role has no wildcard action")
    check('contains(["ec2"], var.target_workload)' in packer_vars, "hashicorp-packer rejects non-EC2 targets")
    check("^= [" in packer_vars or "^= [0-9]+" in packer_vars, "hashicorp-packer pins exact plugin version")

    boundary_main = read(tf_root / "modules/boundary/main.tf") if (tf_root / "modules/boundary/main.tf").is_file() else ""
    boundary_user = read(tf_root / "modules/boundary/user_data.sh.tftpl") if (tf_root / "modules/boundary/user_data.sh.tftpl").is_file() else ""
    boundary_outputs = read(tf_root / "modules/boundary/outputs.tf") if (tf_root / "modules/boundary/outputs.tf").is_file() else ""
    for token in ("associate_public_ip_address = false", 'http_tokens                 = "required"', "encrypted             = true", "terraform_data", 'startswith(var.vault_addr, "https://")', "var.vault_role"):
        check(token in boundary_main, f"boundary integration guardrail: {token}")
    for token in ("BOUNDARY_VAULT_TOKEN", "BOUNDARY_DATABASE_URL", "vault {"):
        check(token in boundary_user, f"boundary user_data integration reference: {token}")
    check('token   = "' not in boundary_user.replace('token   = "env://BOUNDARY_VAULT_TOKEN"', ""), "boundary user_data embeds no literal Vault token")
    check("application_auth_replaced" in boundary_outputs and "value       = false" in boundary_outputs, "boundary module output confirms application auth not replaced")

    nomad_main = read(tf_root / "modules/nomad-lab/main.tf") if (tf_root / "modules/nomad-lab/main.tf").is_file() else ""
    nomad_vars = read(tf_root / "modules/nomad-lab/variables.tf") if (tf_root / "modules/nomad-lab/variables.tf").is_file() else ""
    nomad_user = read(tf_root / "modules/nomad-lab/user_data.sh.tftpl") if (tf_root / "modules/nomad-lab/user_data.sh.tftpl").is_file() else ""
    for token in ("associate_public_ip_address = false", 'http_tokens                 = "required"', "encrypted             = true", "terraform_data", 'var.primary_runtime == "ecs-fargate"', "var.comparison_only == true", "comparison-only"):
        check(token in nomad_main, f"nomad-lab integration guardrail: {token}")
    for token in ('var.primary_runtime == "ecs-fargate"', "var.comparison_only == true"):
        check(token in nomad_vars, f"nomad-lab variable validation: {token}")
    for token in ("bootstrap_expect = ${server_count}", "acl {", "disable_hostname = true", "client {"):
        check(token in nomad_user, f"nomad-lab user_data integration guardrail: {token}")

    vault_module = tf_root / "modules" / "hashicorp-vault"
    check(not vault_module.exists(), "modules/hashicorp-vault remains NOT CREATED and approval-gated")
    check(cloud_vault_lab.is_file(), "reference 43 CLOUD_VAULT_LAB.md exists")
    cloud_vault_text = read(cloud_vault_lab) if cloud_vault_lab.is_file() else ""
    for token in ("modules/hashicorp-vault", "Required gates before any cloud Vault apply", "NOT_VERIFIED", "NOT_ASSESSED"):
        check(token in cloud_vault_text, f"reference 43 cloud Vault gate records: {token}")

    aws_dev_main = tf_root / "environments" / "aws-dev" / "main.tf"
    check(aws_dev_main.is_file(), "aws-dev root main.tf exists")
    aws_dev_text = read(aws_dev_main) if aws_dev_main.is_file() else ""
    for marker in ("modules/consul", "modules/boundary", "modules/nomad-lab", "modules/hashicorp-packer", "modules/hashicorp-vault", "hashicorp-ecosystem", "hashicorp-certification"):
        check(marker not in aws_dev_text, f"aws-dev root does not reference {marker}")

    lab_58 = tf_root / "labs" / "58-hashicorp-ecosystem"
    check(lab_58.is_dir(), "reference 58 isolated Terraform lab root preserved")
    lock_58 = read(lab_58 / ".terraform.lock.hcl") if (lab_58 / ".terraform.lock.hcl").is_file() else ""
    check('version     = "6.75.0"' in lock_58 and "registry.terraform.io/hashicorp/aws" in lock_58, "reference 58 lab lockfile still pins hashicorp/aws 6.75.0")

    for module in INTEGRATION_MODULES:
        base = tf_root / "modules" / module
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            relative = path.relative_to(tf_root).as_posix()
            if any(part in {"__pycache__", ".terraform", ".pytest_cache"} for part in path.relative_to(base).parts):
                errors.append(f"cache residue in integration module path: {relative}")
                continue
            if path.name in {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan", "crash.log"} or path.name.endswith((".tfstate", ".tfstate.backup", ".tfplan")):
                errors.append(f"state/plan residue in integration module path: {relative}")
            if path.suffix in {".tf", ".tftpl", ".md"}:
                content = read(path)
                for label, pattern in SECRET_PATTERNS:
                    check(not pattern.search(content), f"{relative} contains no {label}")
    if aws_dev_main.parent.exists():
        for path in sorted(aws_dev_main.parent.iterdir()):
            if path.name in {"terraform.tfvars", "backend.hcl", "terraform.tfstate", "terraform.tfplan", "crash.log", ".terraform"}:
                errors.append(f"unexpected state/cache residue in aws-dev root: {path.name}")

    certification_lab_tf = sorted(p.as_posix() for p in PROJECT_ROOT.rglob("*.tf"))
    check(not certification_lab_tf, "certification lab contains no Terraform root/module files")

    return {
        "section": "terraform-integration",
        "passed": not errors,
        "errors": errors,
        "checks_passed": len(checks),
        "checks": checks,
        "integration_modules": list(INTEGRATION_MODULES),
        "hashicorp_vault_module": "NOT CREATED",
        "product_binaries_executed": "NOT EXECUTED",
        "docker_drills_executed": "NOT EXECUTED",
        "packer_build_executed": "NOT EXECUTED",
        "cloud_actions": "NOT EXECUTED",
    }


def validate_certification_lab(
    root: Path = PROJECT_ROOT,
    tf_root: Path = DEFAULT_TF_ROOT,
    cloud_vault_lab: Path = CLOUD_VAULT_LAB,
) -> dict[str, Any]:
    config_report = validate_catalog_and_drills(root)
    integration_report = validate_terraform_integration(tf_root, cloud_vault_lab)
    errors = [f"configs/drills: {item}" for item in config_report["errors"]] + [f"terraform-integration: {item}" for item in integration_report["errors"]]
    return {
        "reference": "59",
        "local_lab_only": True,
        "passed": not errors,
        "errors": errors,
        "checks_passed": config_report["checks_passed"] + integration_report["checks_passed"],
        "sections": [config_report, integration_report],
        "product_binaries_executed": "NOT EXECUTED",
        "docker_drills_executed": "NOT EXECUTED",
        "packer_build_executed": "NOT EXECUTED",
        "cloud_actions": "NOT EXECUTED",
    }


def _mutations() -> list[tuple[str, str, Any]]:
    def replace_text(old: str, new: str, count: int = -1):
        def apply(path: Path) -> None:
            text = path.read_text(encoding="utf-8")
            if old not in text:
                raise ValueError(f"mutation text not found in {path}: {old}")
            path.write_text(text.replace(old, new, count), encoding="utf-8")
        return apply

    def edit_json(mutator):
        def apply(path: Path) -> None:
            data = json.loads(path.read_text(encoding="utf-8"))
            mutator(data)
            path.write_text(json.dumps(data), encoding="utf-8")
        return apply

    def add_kv_secret(data: dict) -> None:
        data["feature"]["database"] = {"pass" + "word": "synthetic-forbidden-value"}

    def remove_revocation(data: dict) -> None:
        data["roles"]["cert-order-readonly"].pop("revocation_statements", None)

    def unbounded_ttl(data: dict) -> None:
        data["roles"]["cert-order-readonly"]["max_ttl"] = "24h"

    def unbounded_session(data: dict) -> None:
        data["targets"][0]["session_max_seconds"] = 86400

    def catalog_bad_runtime(data: dict) -> None:
        data["runtime_decision"]["primary_runtime"] = "nomad"

    def catalog_bad_exam(data: dict) -> None:
        data["official_source_verification"]["exam_versions_claimed"] = True

    def drill_executed(data: dict) -> None:
        data["status"] = "EXECUTED"

    def drill_drop_revocation(data: dict) -> None:
        data["revocation_and_teardown"] = []

    def drill_cloud_command(data: dict) -> None:
        data["steps"][0]["commands"].append("aws s3 ls")

    return [
        ("vault policy wildcard path", "vault/policies/order-service-readonly.hcl", replace_text('path "secret/data/ecom/cert/order/config"', 'path "*"')),
        ("vault payment isolation removed", "vault/policies/order-service-readonly.hcl", replace_text('capabilities = ["deny"]', 'capabilities = ["read"]')),
        ("vault database role missing revocation", "vault/database-roles.json", edit_json(remove_revocation)),
        ("vault database role unbounded TTL", "vault/database-roles.json", edit_json(unbounded_ttl)),
        ("vault audit raw logging enabled", "vault/audit-device.json", replace_text('"log_raw": "false"', '"log_raw": "true"')),
        ("consul ACL default allow", "consul/consul.hcl", replace_text('default_policy = "deny"', 'default_policy = "allow"')),
        ("consul non-loopback bind", "consul/consul.hcl", replace_text('bind_addr  = "127.0.0.1"', 'bind_addr  = "0.0.0.0"')),
        ("consul UI enabled", "consul/consul.hcl", replace_text("enabled = false", "enabled = true", 1)),
        ("consul secret-like KV key", "consul/kv-non-secret.json", edit_json(add_kv_secret)),
        ("packer unpinned plugin", "packer/cert-ami.pkr.hcl", replace_text('version = "= 1.8.4"', 'version = "~> 1.8.0"')),
        ("packer public IP enabled", "packer/cert-ami.pkr.hcl", replace_text("associate_public_ip_address = false", "associate_public_ip_address = true")),
        ("packer IMDSv2 optional", "packer/cert-ami.pkr.hcl", replace_text('http_tokens                 = "required"', 'http_tokens                 = "optional"')),
        ("packer boot encryption disabled", "packer/cert-ami.pkr.hcl", replace_text("encrypt_boot                = true", "encrypt_boot                = false")),
        ("boundary literal Vault token", "boundary/controller.hcl", replace_text('token   = "env://BOUNDARY_VAULT_TOKEN"', "token   = " + chr(34) + "BLOCKED_LITERAL_VALUE" + chr(34))),
        ("boundary non-HTTPS Vault", "boundary/controller.hcl", replace_text("https://vault.ecom.internal:8200", "http://vault.ecom.internal:8200")),
        ("boundary unbounded session", "boundary/targets.json", edit_json(unbounded_session)),
        ("nomad latest image tag", "nomad/cert-probe.nomad.hcl", replace_text("python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c", "python:latest")),
        ("nomad primary runtime claim", "nomad/server.hcl", replace_text("ECS Fargate remains the primary platform runtime", "Nomad is the primary platform runtime")),
        ("catalog primary runtime changed", "catalog/certification-map.json", edit_json(catalog_bad_runtime)),
        ("catalog exam version claimed", "catalog/certification-map.json", edit_json(catalog_bad_exam)),
        ("drill marked executed", "drills/vault.json", edit_json(drill_executed)),
        ("drill loses revocation and teardown", "drills/vault.json", edit_json(drill_drop_revocation)),
        ("drill includes cloud command", "drills/vault.json", edit_json(drill_cloud_command)),
        ("drill docker run binds all interfaces", "drills/vault.json", replace_text("127.0.0.1:18200:8200", "8200:8200")),
        ("readme drops NOT EXECUTED", "README.md", replace_text("NOT EXECUTED", "EXECUTED")),
    ]


def run_policy_mutation_checks(root: Path = PROJECT_ROOT) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    for label, relative, mutator in _mutations():
        with tempfile.TemporaryDirectory(prefix="hc59-mutation-") as temp_dir:
            copied = Path(temp_dir) / "hashicorp-certification"
            shutil.copytree(root, copied, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"))
            target = copied / relative
            try:
                mutator(target)
            except Exception as error:
                results.append({"mutation": label, "file": relative, "rejected": False, "error": f"mutation setup failed: {error}"})
                continue
            report = validate_catalog_and_drills(copied)
            results.append({
                "mutation": label,
                "file": relative,
                "rejected": not report["passed"],
                "errors": len(report["errors"]),
            })
    failed = [item for item in results if not item["rejected"]]
    return {
        "passed": not failed,
        "mutations_tested": len(results),
        "mutations_rejected": len(results) - len(failed),
        "failed_mutations": failed,
        "results": results,
    }


def _terraform_mutations() -> list[tuple[str, str, str, str]]:
    return [
        ("consul public IP enabled", "modules/consul/main.tf", "associate_public_ip_address = false", "associate_public_ip_address = true"),
        ("packer failed scan allowed", "modules/hashicorp-packer/main.tf", 'var.scan_result == "PASS"', 'var.scan_result == "FAIL"'),
        ("nomad primary runtime changed", "modules/nomad-lab/main.tf", 'var.primary_runtime == "ecs-fargate"', 'var.primary_runtime == "nomad"'),
        ("boundary non-HTTPS Vault", "modules/boundary/main.tf", 'startswith(var.vault_addr, "https://")', 'startswith(var.vault_addr, "http://")'),
        ("aws-dev wired to consul module", "environments/aws-dev/main.tf", "module \"network\"", "module \"network\" { source = \"../../modules/consul\" }\nmodule \"network\""),
    ]


def run_terraform_integration_mutation_checks(tf_root: Path = DEFAULT_TF_ROOT, cloud_vault_lab: Path = CLOUD_VAULT_LAB) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    for label, relative, old, new in _terraform_mutations():
        with tempfile.TemporaryDirectory(prefix="hc59-tf-mutation-") as temp_dir:
            temp_tf = Path(temp_dir) / "terraform"
            for module in INTEGRATION_MODULES:
                shutil.copytree(tf_root / "modules" / module, temp_tf / "modules" / module)
            aws_dir = temp_tf / "environments" / "aws-dev"
            aws_dir.mkdir(parents=True)
            aws_text = read(tf_root / "environments" / "aws-dev" / "main.tf")
            (aws_dir / "main.tf").write_text(aws_text, encoding="utf-8")
            lab_dir = temp_tf / "labs" / "58-hashicorp-ecosystem"
            lab_dir.mkdir(parents=True)
            (lab_dir / ".terraform.lock.hcl").write_text(read(tf_root / "labs" / "58-hashicorp-ecosystem" / ".terraform.lock.hcl"), encoding="utf-8")
            target = temp_tf / relative
            text = target.read_text(encoding="utf-8")
            if old not in text:
                results.append({"mutation": label, "file": relative, "rejected": False, "error": "mutation text not found"})
                continue
            target.write_text(text.replace(old, new, 1), encoding="utf-8")
            report = validate_terraform_integration(temp_tf, cloud_vault_lab)
            results.append({
                "mutation": label,
                "file": relative,
                "rejected": not report["passed"],
                "errors": len(report["errors"]),
            })
    with tempfile.TemporaryDirectory(prefix="hc59-tf-vault-module-") as temp_dir:
        temp_tf = Path(temp_dir) / "terraform"
        for module in INTEGRATION_MODULES:
            shutil.copytree(tf_root / "modules" / module, temp_tf / "modules" / module)
        aws_dir = temp_tf / "environments" / "aws-dev"
        aws_dir.mkdir(parents=True)
        (aws_dir / "main.tf").write_text(read(tf_root / "environments" / "aws-dev" / "main.tf"), encoding="utf-8")
        lab_dir = temp_tf / "labs" / "58-hashicorp-ecosystem"
        lab_dir.mkdir(parents=True)
        (lab_dir / ".terraform.lock.hcl").write_text(read(tf_root / "labs" / "58-hashicorp-ecosystem" / ".terraform.lock.hcl"), encoding="utf-8")
        vault_dir = temp_tf / "modules" / "hashicorp-vault"
        vault_dir.mkdir(parents=True)
        (vault_dir / "main.tf").write_text("# future module must remain absent in reference 59\n", encoding="utf-8")
        report = validate_terraform_integration(temp_tf, cloud_vault_lab)
        results.append({"mutation": "hashicorp-vault module created", "file": "modules/hashicorp-vault/main.tf", "rejected": not report["passed"], "errors": len(report["errors"])})
    failed = [item for item in results if not item["rejected"]]
    return {
        "passed": not failed,
        "mutations_tested": len(results),
        "mutations_rejected": len(results) - len(failed),
        "failed_mutations": failed,
        "results": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate reference 59 local HashiCorp certification lab artifacts.")
    parser.add_argument("--output", help="Optional path to write the JSON report instead of stdout.")
    parser.add_argument("--check-policy-mutations", action="store_true", help="Run offline unsafe config/catalog/drill mutation self-tests.")
    parser.add_argument("--check-terraform-integration", action="store_true", help="Validate existing Terraform module integration contracts only.")
    parser.add_argument("--check-terraform-mutations", action="store_true", help="Run offline Terraform integration mutation self-tests.")
    args = parser.parse_args()

    if args.check_policy_mutations:
        report = run_policy_mutation_checks()
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["passed"] else 1
    if args.check_terraform_integration:
        report = validate_terraform_integration()
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["passed"] else 1
    if args.check_terraform_mutations:
        report = run_terraform_integration_mutation_checks()
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["passed"] else 1

    report = validate_certification_lab()
    payload = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
