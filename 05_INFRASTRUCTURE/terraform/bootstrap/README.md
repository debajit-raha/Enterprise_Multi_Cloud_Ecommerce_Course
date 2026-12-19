# Terraform bootstrap root (state bucket + KMS encryption + S3 native lockfile)

Run this root **once per approved AWS account**, after the reference 44 approval checklist
(`04_APPLICATION/ecommerce-platform/platform/aws-account/approval-checklist.md`) is signed and
account/region/budget/teardown approval is recorded, and **before** `environments/aws-dev` apply.

It creates only the remote-state foundation:
- an S3 bucket for Terraform remote state with versioning, SSE-KMS, all four public-access
  blocks, `BucketOwnerEnforced`, TLS-only and KMS-only write bucket policy, and lifecycle expiry
  of non-current versions after 90 days plus 7-day multipart-upload abort;
- a KMS key/alias (`alias/<project>-<environment>-state`) with rotation enabled, a 7–30 day
  deletion window (default 7), and root + S3 service-use permissions;
- **S3 native Terraform state locking** via `use_lockfile = true` instead of a DynamoDB lock
  table.

**COMP-01 compatibility item:** `use_lockfile = true` requires Terraform `>= 1.10.0`. This root
pins `required_version = ">= 1.10.0"` and was locally validated with Terraform `1.17.2` using
mock-provider tests and `init -backend=false` (3 tests passed). Real S3 conditional-write locking
and all AWS API calls remain **NOT EXECUTED** until an approved bootstrap apply.

## Inputs to edit (local only; never commit)

```bash
cd 05_INFRASTRUCTURE/terraform
cp bootstrap/terraform.tfvars.example bootstrap/terraform.tfvars   # ignored by Git
```

Edit `bootstrap/terraform.tfvars`:
- `aws_account_id` — replace `111122223333` with the approved **12-digit** AWS account ID;
  `providers.tf` also enforces `allowed_account_ids = [var.aws_account_id]`.
- `aws_region` — default `us-east-1`; must match the approved region and the later backend.
- `expiry` — `persistent` (normal for persistent state infrastructure) or `YYYY-MM-DD`;
  validation rejects other formats.
- `owner`, `cost_center`, `data_class`, `project`, `environment`.
- Optional `state_bucket_name` — default is lowercase
  `ecommerce-bootstrap-tfstate-<account-id>`. S3 bucket names are globally unique; if that name
  is already taken (not expected because the account ID is in the name), set a different
  lowercase, 3–63 character bucket name here.
- Optional `state_admin_principals` — list of IAM role/user ARNs allowed to use the state key
  and KMS key, e.g. your IAM Identity Center/SSO admin role ARN
  `arn:aws:iam::<account-id>:role/aws-reserved/sso.amazonaws.com/AWSReservedSSO_<RoleName>_<suffix>`.
  Find the exact ARN with the approved admin profile (for example
  `aws iam list-roles --query "Roles[?contains(RoleName, 'AWSReservedSSO')].Arn" --output table`).
  Leaving this empty is valid; add your admin role if it needs explicit key/state access.
- Optional `deletion_window_in_days` — KMS waiting period, AWS allows **7–30** days; default `7`.

## Credentials and exact approved sequence

```bash
# Prerequisite: ~/.aws/config has an approved SSO profile (see reference 44 cli-profiles.example)
aws sso login --profile course-dev
export AWS_PROFILE=course-dev

terraform -chdir=bootstrap init                # no remote backend: state is local at bootstrap/terraform.tfstate
terraform -chdir=bootstrap fmt -check
terraform -chdir=bootstrap validate
terraform -chdir=bootstrap plan -out=bootstrap.tfplan
# Human review of plan/budget/account/region, then SEPARATE explicit approval before:
terraform -chdir=bootstrap apply bootstrap.tfplan
rm -f bootstrap/bootstrap.tfplan               # never commit plan/state
terraform -chdir=bootstrap output
```

Safety notes:
- `backend.hcl` is **not** configured for bootstrap (it creates the bucket that will hold the
  environment state). Local validation uses `init -backend=false`; that is not a substitute for
  this approved apply and does not persist cloud state.
- The applied state file is **`bootstrap/terraform.tfstate`** (ignored by Git, local to the
  operator). Store it securely outside Git, for example in an encrypted password-manager item or
  an encrypted backup location with access control. If lost, recovery requires `terraform import`
  of the bucket/KMS key/alias/policies using AWS CLI evidence; keep the state backup and an
  approved admin/break-glass path.
- `terraform destroy` on this root is **not guarded in code**. `force_destroy = false` makes
  deletion fail while the versioned bucket still contains objects/versions, which is a safety
  net, not an approval mechanism. Never destroy the bucket or schedule KMS key deletion while any
  environment state uses them; empty/archive state only under an approved teardown plan. The KMS
  deletion window (7–30 days) permits cancellation during that window.
- No cross-region replication or bucket access logging is configured (single-region lab);
  billing/cost still applies to S3 storage and KMS requests.

## After approved apply — feed the environment backend

Copy the bootstrap outputs into the ignored environment backend file using the example template:

```bash
cd 05_INFRASTRUCTURE/terraform
cp environments/aws-dev/backend.hcl.example environments/aws-dev/backend.hcl
BUCKET="$(terraform -chdir=bootstrap output -raw state_bucket_name)"
KMS_KEY="$(terraform -chdir=bootstrap output -raw state_kms_key_arn)"
export AWS_PROFILE=course-dev
python3 - "$BUCKET" "$KMS_KEY" <<'PY'
from pathlib import Path
import sys
bucket, kms_key = sys.argv[1], sys.argv[2]
p = Path("environments/aws-dev/backend.hcl")
text = p.read_text().replace("REPLACE_WITH_BOOTSTRAP_STATE_BUCKET", bucket).replace(
    "REPLACE_WITH_BOOTSTRAP_KMS_KEY_ARN", kms_key
)
p.write_text(text)
PY
```

Keep `key = "env/aws-dev/terraform.tfstate"`, `encrypt = true`, `use_lockfile = true`, and set
`region` in `backend.hcl` to the same approved region as `aws_region`. Then follow
`environments/aws-dev/README.md`; real plan/apply still requires separate approval. Runtime/edge
prerequisites are documented in reference 46, policy/structure scanners in reference 49, and
guarded teardown/residual in `06_OPERATIONS/environment-lifecycle/README.md` (reference 52).

## Local-only validation (no credentials, no cloud)

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/validate-terraform.sh   # fmt + static checks + mock-provider 3 bootstrap tests + 9 env tests + runtime harness + secret scan
```

`validate-terraform.sh` only runs `init -backend=false`, `validate` and `terraform test` with
`mock_provider "aws"`; it never runs plan/apply against AWS.
