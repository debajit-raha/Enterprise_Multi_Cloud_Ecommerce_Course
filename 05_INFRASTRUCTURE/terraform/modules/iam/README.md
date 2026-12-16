# iam Terraform module (reference 49 documentation)

## Purpose
ECS task execution role plus 8 least-privilege per-service task roles with inline JSON policies (mock-provider testable, no data sources).

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, service_names, ecr_repository_arns, log_group_arns, kms_key_arn, dynamodb_table_arn, db_secret_arn, invoice_bucket_arn, audit_bucket_arn, payment_webhook_secret_arn, notification_receipt_secret_arn, tags.

## Outputs (summary)
execution_role_arn, execution_role_name, task_role_arns map, task_role_names map.

## Security and cost notes
Execution role can ECR auth/pull, write service logs and inject runtime secrets only for listed secret ARNs; task roles only service-specific DynamoDB/S3/secrets/KMS actions; no iam:* or wildcard Action in task policies.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/iam"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
