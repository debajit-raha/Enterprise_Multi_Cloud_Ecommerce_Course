# secrets Terraform module (reference 49 documentation)

## Purpose
Placeholder Secrets Manager secret containers only (no values in Terraform state) for payment-webhook-secret and notification-receipt-secret.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, secret_names, kms_key_arn, recovery_window_in_days, tags.

## Outputs (summary)
secret_arns map, secret_names map, secret_count.

## Security and cost notes
Only secret containers are managed; no aws_secretsmanager_secret_version or secret values in code/state/tfvars; values populated outside Terraform after approval.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/secrets"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
