# ecr Terraform module (reference 49 documentation)

## Purpose
One immutable, scan-on-push, KMS-encrypted ECR repository per business service with lifecycle retention.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, service_names (8 defaults), image_tag_mutability (default IMMUTABLE), scan_on_push (true), kms_key_arn, max_image_count (10), tags.

## Outputs (summary)
repository_names map, repository_arns map, repository_urls map, repository_count.

## Security and cost notes
IMMUTABLE tags, scan on push, KMS encryption when key ARN supplied, force_delete=false, lifecycle keeps last N images.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/ecr"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
