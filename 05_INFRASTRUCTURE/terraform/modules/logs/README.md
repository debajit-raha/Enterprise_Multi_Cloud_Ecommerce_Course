# logs Terraform module (reference 49 documentation)

## Purpose
One KMS-encrypted CloudWatch log group per service under /aws/ecs/<name_prefix>/<service> with retention.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, log_group_names, retention_days, kms_key_arn, tags.

## Outputs (summary)
log_group_names map, log_group_arns map, log_group_count.

## Security and cost notes
KMS encryption when key ARN provided; retention explicit; service tags applied; log group names match ECS awslogs config.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/logs"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
