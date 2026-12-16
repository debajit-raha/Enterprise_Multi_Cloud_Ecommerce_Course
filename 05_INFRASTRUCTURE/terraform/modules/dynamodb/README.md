# dynamodb Terraform module (reference 49 documentation)

## Purpose
Catalog single-table DynamoDB table with PK/SK, GSI1 (GSI1PK/GSI1SK, ALL projection), on-demand billing, KMS encryption, PITR, stream NEW_AND_OLD_IMAGES and optional deletion protection.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, table_suffix, kms_key_arn, point_in_time_recovery_enabled, deletion_protection_enabled, stream_enabled, tags.

## Outputs (summary)
table_name, table_arn, table_id, stream_enabled, stream_arn.

## Security and cost notes
PAY_PER_REQUEST, SSE-KMS, PITR default true, stream default NEW_AND_OLD_IMAGES, deletion protection variable false for disposable lab default.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/dynamodb"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
