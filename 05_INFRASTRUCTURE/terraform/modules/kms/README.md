# kms Terraform module (reference 49 documentation)

## Purpose
Platform KMS key and alias with rotation enabled and key policy for account root plus CloudWatch Logs, S3 and DynamoDB service use.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_account_id, aws_region, description, deletion_window_in_days, additional_admin_principals, tags.

## Outputs (summary)
key_arn, key_id, alias_name.

## Security and cost notes
Rotation enabled; deletion window default configurable; CloudWatch Logs use constrained by encryption context ARN pattern; additional admins explicit only.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/kms"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
