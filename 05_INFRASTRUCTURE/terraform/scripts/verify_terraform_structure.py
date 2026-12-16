#!/usr/bin/env python3
"""Reference 49 offline Terraform structure/engineering validator.

Checks module/root structure, versions, READMEs, pinned lockfiles, backend hardening,
common tags, input validation, dependency order, tests, and secret/state hygiene.
Never calls AWS and never runs terraform plan/apply."""
from pathlib import Path
import re
import sys

TF = Path(__file__).resolve().parents[1]
MODULES = [
    "network", "security-groups", "kms", "ecr", "iam", "rds-postgres", "dynamodb",
    "s3", "logs", "secrets", "ingress", "ecs-runtime", "edge", "observability",
]
MODULE_ORDER = [
    "kms", "network", "security_groups", "ecr", "dynamodb", "rds", "s3", "logs",
    "secrets", "iam", "ingress", "ecs_runtime", "edge", "observability",
]
COMMON_TAGS = ["env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"]


def text(rel: str) -> str:
    return (TF / rel).read_text()


def main() -> None:
    required = [
        "README.md", ".gitignore", ".tflint.hcl", "policies/README.md", "policies/ecommerce.rego",
        "policies/testdata/insecure.tf.fixture", "policies/testdata/backend_insecure.tf.fixture",
        "bootstrap/versions.tf", "bootstrap/providers.tf", "bootstrap/variables.tf", "bootstrap/locals.tf",
        "bootstrap/main.tf", "bootstrap/outputs.tf", "bootstrap/terraform.tfvars.example", "bootstrap/README.md",
        "bootstrap/.terraform.lock.hcl", "bootstrap/tests/bootstrap_plan.tftest.hcl",
        "environments/aws-dev/versions.tf", "environments/aws-dev/providers.tf",
        "environments/aws-dev/backend.tf", "environments/aws-dev/variables.tf",
        "environments/aws-dev/locals.tf", "environments/aws-dev/main.tf",
        "environments/aws-dev/outputs.tf", "environments/aws-dev/terraform.tfvars.example",
        "environments/aws-dev/backend.hcl.example", "environments/aws-dev/README.md",
        "environments/aws-dev/.terraform.lock.hcl", "environments/aws-dev/tests/plan.tftest.hcl",
        "scripts/validate-terraform.sh", "scripts/validate-terraform-policy.sh",
        "scripts/verify_runtime_contracts.py", "scripts/verify_terraform_structure.py",
        "scripts/bootstrap-service-databases.sql",
    ]
    missing = [rel for rel in required if not (TF / rel).is_file()]
    assert not missing, f"missing required Terraform files: {missing}"

    # Module contract: main/variables/outputs/versions/README each.
    for module in MODULES:
        for fname in ["main.tf", "variables.tf", "outputs.tf", "versions.tf", "README.md"]:
            p = TF / "modules" / module / fname
            assert p.is_file(), f"missing module contract file {p}"
        versions = (TF / "modules" / module / "versions.tf").read_text()
        assert 'required_version = ">= 1.10.0"' in versions, f"{module} versions.tf required_version"
        assert 'source  = "hashicorp/aws"' in versions and 'version = "~> 6.0"' in versions, f"{module} versions.tf aws constraint"
        readme = (TF / "modules" / module / "README.md").read_text()
        for heading in ["## Purpose", "## Requirements", "## Inputs", "## Outputs", "## Security and cost notes", "## Usage"]:
            assert heading in readme, f"{module} README missing {heading}"
        assert len(readme.splitlines()) >= 15, f"{module} README too thin"

    # Root versions/provider/backend/locals/validation/tags.
    for root in ["bootstrap/versions.tf", "environments/aws-dev/versions.tf"]:
        v = text(root)
        assert 'required_version = ">= 1.10.0"' in v and 'source  = "hashicorp/aws"' in v and 'version = "~> 6.0"' in v, root
    assert 'allowed_account_ids = [var.aws_account_id]' in text("environments/aws-dev/providers.tf")
    assert "default_tags" in text("environments/aws-dev/providers.tf") and "local.common_tags" in text("environments/aws-dev/providers.tf")
    backend = text("environments/aws-dev/backend.tf")
    assert 'backend "s3"' in backend and "encrypt      = true" in backend and "use_lockfile = true" in backend
    assert 'key          = "env/aws-dev/terraform.tfstate"' in backend
    for tfvars in ["environments/aws-dev/variables.tf", "bootstrap/variables.tf"]:
        vt = text(tfvars)
        assert re.search(r'variable "aws_account_id"[\s\S]*?can\(regex\("\^\[0-9\]\{12\}\$"', vt), f"{tfvars} account validation"
    env_vars = text("environments/aws-dev/variables.tf")
    assert re.search(r'variable "expiry"[\s\S]*?can\(regex\("\^\[0-9\]\{4\}-\[0-9\]\{2\}-\[0-9\]\{2\}\$"', env_vars), "env expiry validation must require YYYY-MM-DD"
    boot_vars = text("bootstrap/variables.tf")
    assert re.search(r'variable "expiry"[\s\S]*?persistent\|\[0-9\]\{4\}-\[0-9\]\{2\}-\[0-9\]\{2\}', boot_vars), "bootstrap expiry validation must allow persistent or YYYY-MM-DD"
    locals_text = text("environments/aws-dev/locals.tf")
    for key in COMMON_TAGS:
        assert re.search(rf'^\s*{re.escape(key)}\s*=', locals_text, re.M), f"common tag {key} missing"
    assert '"${var.project}-aws-dev-lab"' in locals_text, "project variable should be used in purpose tag"

    # Lockfiles pin hashicorp/aws 6.75.0 with hashes.
    for lock in ["bootstrap/.terraform.lock.hcl", "environments/aws-dev/.terraform.lock.hcl"]:
        lt = text(lock)
        assert 'registry.terraform.io/hashicorp/aws' in lt and 'version     = "6.75.0"' in lt, f"{lock} pin"
        assert lt.count("h1:") >= 1 and "zh:" in lt, f"{lock} provider hashes"

    # Bootstrap state hardening.
    boot = text("bootstrap/main.tf")
    for token in ["enable_key_rotation     = true", "block_public_acls       = true",
                  "ignore_public_acls      = true", "block_public_policy     = true",
                  "restrict_public_buckets = true", "DenyInsecureTransport", "versioning_configuration",
                  "aws:kms", "BucketOwnerEnforced"]:
        assert token in boot, f"bootstrap hardening missing {token}"

    # Module composition order + tags passed to every module.
    main = text("environments/aws-dev/main.tf")
    positions = []
    for name in MODULE_ORDER:
        match = re.search(rf'^module "{name}" \{{', main, re.M)
        assert match, f"module {name} missing from env main.tf"
        positions.append(match.start())
        block = main[match.start():]
        next_mod = re.search(r'\nmodule "|\ncheck "', block[1:])
        body = block[: next_mod.start() + 1] if next_mod else block
        assert "tags" in body, f"module {name} missing tags input"
    assert positions == sorted(positions), "module dependency order changed unexpectedly"
    assert 'check "runtime_required_inputs"' in main
    assert not re.search(r'data\s+"aws_iam_policy_document"', (TF / "modules/iam/main.tf").read_text())

    # Tests exist and include expected runs.
    env_tests = text("environments/aws-dev/tests/plan.tftest.hcl")
    runs = re.findall(r'^run "([^"]+)"', env_tests, re.M)
    assert len(runs) == 9 and len(set(runs)) == 9, runs
    for expected in ["default_plan_is_cost_guarded_and_private", "runtime_cost_surfaces_default_off",
                     "runtime_private_internal_alb_with_alarms", "runtime_edge_full_profile_jwt_throttle_waf_429_cloudfront"]:
        assert expected in runs, expected
    boot_tests = text("bootstrap/tests/bootstrap_plan.tftest.hcl")
    assert len(re.findall(r'^run "', boot_tests, re.M)) == 3

    # Forbidden local-only files committed/left in tree (ignored .terraform cache excluded).
    forbidden = []
    for p in TF.rglob("*"):
        if not p.is_file() or ".terraform" in p.parts:
            continue
        rel = p.relative_to(TF)
        name = p.name
        if name.endswith((".tfstate", ".tfstate.backup", ".tfplan")) or name in {"terraform.tfvars", "backend.hcl", "crash.log"}:
            forbidden.append(str(rel))
        if rel.as_posix().startswith("policies/testdata/"):
            continue  # fixtures intentionally contain insecure HCL and are excluded from production scans
    assert not forbidden, f"state/plan/secret tfvars/backend files must not exist in tree: {forbidden}"

    # Secret patterns in Terraform source/examples/READMEs (not fixtures/scripts).
    secret_patterns = [r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"aws_secret_access_key\s*="]
    for p in TF.rglob("*"):
        if not p.is_file() or ".terraform" in p.parts or "policies/testdata" in p.parts:
            continue
        if p.suffix not in {".tf", ".md", ".example", ".sql", ".py", ".sh"}:
            continue
        content = p.read_text(errors="ignore")
        for pat in secret_patterns:
            assert not re.search(pat, content), f"secret-like pattern {pat} found in {p.relative_to(TF)}"

    # CI / script markers.
    policy_script = text("scripts/validate-terraform-policy.sh")
    for token in ["conftest@sha256:0e77cdf7c1fcde035f3c579e4aaa6664ee2a8be5777eaa9af9f520cdd02280c0",
                  "tflint@sha256:65b9944a9274c4989492c1d79998c2801664bf8a55fddb4bd3a9e6d73a006ddc",
                  "policies/testdata/insecure.tf.fixture", "validate-terraform.sh"]:
        assert token in policy_script, f"policy script missing {token}"

    print(f"OK: reference 49 Terraform structure validated: {len(MODULES)} modules with versions/README contract, "
          "pinned aws 6.75.0 lockfiles, encrypted/locked S3 backend, 7 common tags, validation blocks, 14-module order, "
          "9 env + 3 bootstrap tests, no state/plan/tfvars/secret files")


if __name__ == "__main__":
    main()
