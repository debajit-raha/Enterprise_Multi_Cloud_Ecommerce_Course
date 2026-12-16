# rds-postgres Terraform module (reference 49 documentation)

## Purpose
Private RDS PostgreSQL instance in a DB subnet group with KMS encryption, RDS-managed master password and configurable lab teardown/Multi-AZ/backup settings.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, subnet_ids, security_group_ids, kms_key_arn, instance_class, allocated_storage, engine_version, db_name, username, multi_az, backup_retention_period, deletion_protection, skip_final_snapshot, tags.

## Outputs (summary)
db_instance_id, db_instance_arn, db_endpoint, db_port, db_name, master_user_secret_arn, publicly_accessible, storage_encrypted, deletion_protection, skip_final_snapshot, backup_retention_period, multi_az.

## Security and cost notes
publicly_accessible=false, storage_encrypted=true, KMS key required, manage_master_user_password=true so no DB password is stored in variables/state; disposable lab defaults skip_final_snapshot=true/deletion_protection=false.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/rds-postgres"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
