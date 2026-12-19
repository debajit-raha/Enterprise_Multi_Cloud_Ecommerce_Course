#!/usr/bin/env bash
set -euo pipefail

# Reference 45 + 46 local offline Terraform validation (no AWS credentials/account required).
# Runs fmt/validate/terraform test with mocked AWS provider; NEVER runs terraform plan/apply against AWS.
TF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$TF_DIR/../.." && pwd)"

echo "== Terraform version =="
terraform version

echo "== Format check =="
terraform -chdir="$TF_DIR" fmt -check -recursive

echo "== Static safety checks (no cloud calls) =="
python3 - "$TF_DIR" <<'PY'
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
SENSITIVE_PORTS = {22, 1433, 1521, 2049, 3306, 3389, 5432, 5439, 5984, 6379, 6443, 9200, 9300, 10250, 11211, 27017}


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def require(pattern: str, text: str, label: str) -> None:
    if not re.search(pattern, text, re.S | re.M):
        fail(label)


def resource_blocks(text: str, resource_type: str) -> list[str]:
    pattern = rf'^resource\s+"{re.escape(resource_type)}"\s+"[^"]+"\s*\{{(.*?)^\}}'
    return re.findall(pattern, text, re.S | re.M)


if list(root.rglob("*.tfstate")) or list(root.rglob("*.tfstate.*")):
    fail("tfstate file must not exist in terraform tree")
if list(root.rglob("*.tfplan")):
    fail("tfplan file must not be committed in terraform tree")

rds = (root / "modules/rds-postgres/main.tf").read_text()
require(r"^\s*publicly_accessible\s*=\s*false\s*$", rds, "RDS must set publicly_accessible = false")
require(r"^\s*storage_encrypted\s*=\s*true\s*$", rds, "RDS must set storage_encrypted = true")
require(r"^\s*manage_master_user_password\s*=\s*true\s*$", rds, "RDS master password must be Secrets Manager managed")
if re.search(r"^\s*publicly_accessible\s*=\s*true\s*$", rds, re.M):
    fail("RDS must not be publicly accessible")
if re.search(r"^\s*storage_encrypted\s*=\s*false\s*$", rds, re.M):
    fail("RDS storage encryption must not be disabled")
if re.search(r"^\s*manage_master_user_password\s*=\s*false\s*$", rds, re.M):
    fail("RDS master password must not fall back to a tfvars password")

net = (root / "modules/network/main.tf").read_text()
if len(re.findall(r"^\s*map_public_ip_on_launch\s*=\s*false\s*$", net, re.M)) < 2:
    fail("public and private subnets must set map_public_ip_on_launch = false")
if re.search(r"^\s*map_public_ip_on_launch\s*=\s*true\s*$", net, re.M):
    fail("subnets must not auto-assign public IPs")
require(r'^resource\s+"aws_vpc_endpoint"\s+"s3"\s*\{', net, "S3 gateway VPC endpoint required")
require(r'^resource\s+"aws_vpc_endpoint"\s+"dynamodb"\s*\{', net, "DynamoDB gateway VPC endpoint required")

sg = (root / "modules/security-groups/main.tf").read_text()
require(r"rds_from_service", sg, "RDS ingress rule must exist")
require(r"referenced_security_group_id\s*=\s*aws_security_group\.ecs_service\.id", sg, "RDS ingress must reference the ECS service SG")
if "publicly_accessible" in sg:
    fail("security-groups module must not configure publicly_accessible")


def public_cidr(block: str) -> bool:
    return bool(
        re.search(r'^\s*cidr_ipv4\s*=\s*"0\.0\.0\.0/0"\s*$', block, re.M)
        or re.search(r'^\s*cidr_ipv6\s*=\s*"::/0"\s*$', block, re.M)
        or re.search(r'cidr_blocks\s*=\s*\[[^\]]*"0\.0\.0\.0/0"', block, re.S)
    )


def rule_ports(block: str) -> list[int]:
    return [int(match) for match in re.findall(r"^\s*(?:from_port|to_port)\s*=\s*(\d+)\s*$", block, re.M)]


def check_ingress_block(block: str, label: str) -> None:
    ports = rule_ports(block)
    if 5432 in ports and not re.search(r"(?:referenced_security_group_id|source_security_group_id)\s*=", block):
        fail(f"{label} PostgreSQL ingress must reference a security group, not a CIDR")
    if public_cidr(block):
        if not ports or any(port not in {80, 443} for port in ports):
            fail(f"{label} exposes non-HTTP/HTTPS or all ports to 0.0.0.0/0")


for modern_ingress in resource_blocks(sg, "aws_vpc_security_group_ingress_rule"):
    check_ingress_block(modern_ingress, "aws_vpc_security_group_ingress_rule")
for legacy_rule in resource_blocks(sg, "aws_security_group_rule"):
    if not re.search(r'^\s*type\s*=\s*"egress"\s*$', legacy_rule, re.M):
        check_ingress_block(legacy_rule, "aws_security_group_rule")

backend = (root / "environments/aws-dev/backend.tf").read_text()
require(r'^\s*backend\s+"s3"\s*\{', backend, "aws-dev must use the S3 backend")
require(r"^\s*use_lockfile\s*=\s*true\s*$", backend, "S3 backend must enable native use_lockfile")
require(r"^\s*encrypt\s*=\s*true\s*$", backend, "S3 backend must enable encrypt")

bootstrap = (root / "bootstrap/main.tf").read_text()
require(r"^\s*enable_key_rotation\s*=\s*true\s*$", bootstrap, "state KMS key rotation must be enabled")
for flag in ["block_public_acls", "ignore_public_acls", "block_public_policy", "restrict_public_buckets"]:
    require(rf"^\s*{flag}\s*=\s*true\s*$", bootstrap, f"state bucket public access block {flag} must be true")
require(r"DenyInsecureTransport", bootstrap, "state bucket policy must deny insecure transport")
require(r"StringNotEquals\s*=\s*\{\s*\"s3:x-amz-server-side-encryption\"\s*=\s*\"aws:kms\"", bootstrap, "state bucket policy must deny non-KMS writes")

aws_lockfiles: list[Path] = []
for lock in sorted(root.rglob(".terraform.lock.hcl")):
    rel_parts = lock.relative_to(root).parts
    if ".terraform" in rel_parts:
        continue
    versions = lock.parent / "versions.tf"
    if versions.is_file() and "hashicorp/aws" in versions.read_text():
        aws_lockfiles.append(lock)
        lock_text = lock.read_text()
        if "registry.terraform.io/hashicorp/aws" not in lock_text:
            fail(f"AWS root lockfile must pin hashicorp/aws: {lock}")
        if "h1:" not in lock_text or "zh:" not in lock_text:
            fail(f"AWS root lockfile must include provider hashes: {lock}")
for required_lock in [root / "bootstrap/.terraform.lock.hcl", root / "environments/aws-dev/.terraform.lock.hcl"]:
    if required_lock not in aws_lockfiles:
        fail(f"missing required AWS root lockfile: {required_lock}")

iam = (root / "modules/iam/main.tf").read_text()
require(r"ecr:GetAuthorizationToken", iam, "execution role must allow ECR authorization")
require(r"secretsmanager:GetSecretValue", iam, "task roles must allow Secrets Manager reads")
if "iam:*" in iam:
    fail("task/execution roles must not have iam:*")
if re.search(r'^\s*Action\s*=\s*"\*"\s*$', iam, re.M) or re.search(r'Action\s*=\s*\[\s*"\*"\s*\]', iam):
    fail("IAM inline policy must not use wildcard Action")

vars_tf = (root / "environments/aws-dev/variables.tf").read_text()
for flag in ["enable_runtime", "enable_internal_alb", "enable_public_alb", "enable_edge_full_profile"]:
    if not re.search(rf'variable\s+"{flag}"\s*\{{\s*type\s*=\s*bool\s*default\s*=\s*false\s*\}}', vars_tf):
        fail(f"{flag} must default to false")

runtime = (root / "modules/ecs-runtime/main.tf").read_text()
require(r"^\s*assign_public_ip\s*=\s*false\s*$", runtime, "ECS tasks must not receive public IPs")
require(r"rollback\s*=\s*true", runtime, "ECS deployment circuit breaker rollback required")
require(r"deployment_circuit_breaker", runtime, "ECS deployment circuit breaker required")
require(r"ECSServiceAverageCPUUtilization", runtime, "ECS CPU target tracking metric required")
require(r'^resource\s+"aws_appautoscaling_policy"', runtime, "ECS autoscaling policy required")

edge = (root / "modules/edge/main.tf").read_text()
require(r'connection_type\s*=\s*"VPC_LINK"', edge, "API Gateway integration must use VPC_LINK")
require(r'authorization_type\s*=\s*"JWT"', edge, "API route must require JWT authorization")
require(r"response_code\s*=\s*429", edge, "WAF rate rule must return 429")
require(r"critical-route-rate-limit", edge, "critical route WAF rate limit rule required")
require(r"critical_waf_rate_limit", edge, "critical route WAF limit variable required")
require(r'viewer_protocol_policy\s*=\s*"redirect-to-https"', edge, "CloudFront must redirect viewers to HTTPS")

ingress = (root / "modules/ingress/main.tf").read_text()
require(r"^\s*internal\s*=\s*true\s*$", ingress, "internal ALB must be internal")
require(r"ELBSecurityPolicy-TLS13-1-2-2021-06", (root / "modules/ingress/variables.tf").read_text(), "TLS13 listener policy required")
require(r"DenyInsecureTransport", ingress, "ALB log bucket must deny insecure transport")
require(r'^resource\s+"aws_s3_bucket_public_access_block"', ingress, "ALB log bucket must block public access")

print("OK: static Terraform safety checks passed (private RDS, no public DB ingress, no public IP subnets, KMS rotation, TLS-only state bucket, S3 native lockfile, pinned AWS root lockfiles, no wildcard IAM actions, runtime/ALB/edge/WAF/CloudFront opt-in and private by default)")
PY

echo "== Bootstrap: init (no backend), validate, terraform test =="
terraform -chdir="$TF_DIR/bootstrap" init -backend=false -input=false -lockfile=readonly
terraform -chdir="$TF_DIR/bootstrap" validate
terraform -chdir="$TF_DIR/bootstrap" test

echo "== aws-dev environment: init (no backend), validate, terraform test (mock_provider plan assertions) =="
terraform -chdir="$TF_DIR/environments/aws-dev" init -backend=false -input=false -lockfile=readonly
terraform -chdir="$TF_DIR/environments/aws-dev" validate
terraform -chdir="$TF_DIR/environments/aws-dev" test

echo "== Reference 46 runtime/ingress/observability contract + local 429 harness =="
python3 "$TF_DIR/scripts/verify_runtime_contracts.py"

echo "== Secret scan on terraform tree =="
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$TF_DIR"

echo "OK: reference 45+46 local Terraform validation passed. NO terraform plan/apply against AWS was executed."
