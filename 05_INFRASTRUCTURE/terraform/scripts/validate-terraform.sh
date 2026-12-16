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
import re, sys
root = Path(sys.argv[1])
assert not list(root.rglob('*.tfstate')), 'tfstate file must not be committed in terraform tree'
rds = (root/'modules/rds-postgres/main.tf').read_text()
assert 'publicly_accessible                   = false' in rds or re.search(r'publicly_accessible\s*=\s*false', rds), 'RDS must be private'
assert 'storage_encrypted' in rds and '= true' in rds
assert 'manage_master_user_password' in rds and '= true' in rds, 'RDS master password must be managed, not stored in tfvars'
net = (root/'modules/network/main.tf').read_text()
assert net.count('map_public_ip_on_launch = false') >= 2, 'public and private subnets must not auto-assign public IPs'
assert 'aws_vpc_endpoint' in net and 's3' in net and 'dynamodb' in net
sg = (root/'modules/security-groups/main.tf').read_text()
assert 'rds_from_service' in sg and 'referenced_security_group_id' in sg
assert not re.search(r'resource\s+"aws_security_group_rule"[\s\S]*?to_port\s*=\s*5432[\s\S]*?0\.0\.0\.0/0', sg), 'no public DB ingress'
assert 'publicly_accessible' not in sg
backend = (root/'environments/aws-dev/backend.tf').read_text()
assert 'use_lockfile = true' in backend and 'encrypt      = true' in backend
bootstrap = (root/'bootstrap/main.tf').read_text()
assert 'enable_key_rotation     = true' in bootstrap
assert 'block_public_acls       = true' in bootstrap
assert 'DenyInsecureTransport' in bootstrap
for lock in [root/'bootstrap/.terraform.lock.hcl', root/'environments/aws-dev/.terraform.lock.hcl']:
    assert lock.is_file() and 'hashicorp/aws' in lock.read_text(), f'missing provider lockfile {lock}'
iam = (root/'modules/iam/main.tf').read_text()
assert 'ecr:GetAuthorizationToken' in iam and 'secretsmanager:GetSecretValue' in iam
assert 'iam:*' not in iam, 'task/execution roles must not have iam:*'
assert 'Action   = "*"' not in iam and 'Action = "*"' not in iam
vars_tf = (root/'environments/aws-dev/variables.tf').read_text()
for flag in ['enable_runtime', 'enable_internal_alb', 'enable_public_alb', 'enable_edge_full_profile']:
    assert re.search(rf'variable "{flag}" \{{\s*type\s*=\s*bool\s*default\s*=\s*false', vars_tf), f'{flag} must default to false'
runtime = (root/'modules/ecs-runtime/main.tf').read_text()
assert 'assign_public_ip = false' in runtime, 'ECS tasks must not receive public IPs'
assert 'rollback = true' in runtime and 'deployment_circuit_breaker' in runtime, 'ECS circuit breaker rollback required'
assert 'ECSServiceAverageCPUUtilization' in runtime and 'aws_appautoscaling_policy' in runtime, 'ECS autoscaling required'
edge = (root/'modules/edge/main.tf').read_text()
assert 'connection_type        = "VPC_LINK"' in edge or re.search(r'connection_type\s*=\s*"VPC_LINK"', edge)
assert re.search(r'authorization_type\s*=\s*"JWT"', edge), 'API route must use JWT authorizer'
assert re.search(r'response_code\s*=\s*429', edge), 'WAF rate rule must return 429'
assert 'critical-route-rate-limit' in edge and 'critical_waf_rate_limit' in edge, 'critical route WAF limit required'
assert re.search(r'viewer_protocol_policy\s*=\s*"redirect-to-https"', edge), 'CloudFront must redirect to HTTPS'
ingress = (root/'modules/ingress/main.tf').read_text()
assert re.search(r'internal\s*=\s*true', ingress), 'Internal ALB must be internal'
assert 'ELBSecurityPolicy-TLS13-1-2-2021-06' in (root/'modules/ingress/variables.tf').read_text()
assert 'DenyInsecureTransport' in ingress and 'aws_s3_bucket_public_access_block' in ingress
assert not list(root.rglob('*.tfplan')), 'plan files must not be committed in terraform tree'
print('OK: static Terraform safety checks passed (private RDS, no public DB ingress, no public IP subnets, KMS rotation, TLS-only state bucket, S3 native lockfile, pinned lockfiles, no wildcard IAM actions, runtime/ALB/edge/WAF/CloudFront opt-in and private by default)')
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
