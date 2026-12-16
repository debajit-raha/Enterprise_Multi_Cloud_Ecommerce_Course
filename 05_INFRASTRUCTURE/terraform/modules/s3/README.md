# s3 Terraform module (reference 49 documentation)

## Purpose
Per-account invoice-documents, audit-archive and flink-checkpoints buckets with SSE-KMS, versioning, public-access block, ownership enforced, lifecycle expiry and TLS-only policy.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_account_id, kms_key_arn, buckets map(object versioning/force_destroy/lifecycle_days), tags.

## Outputs (summary)
bucket_names map, bucket_arns map, bucket_ids map, versioning_enabled map, public_access_blocked map.

## Security and cost notes
Block all public access/ACLs/policy, BucketOwnerEnforced, SSE-KMS with bucket key, DenyInsecureTransport policy, lifecycle expiry and multipart abort; force_destroy=true only for disposable lab buckets.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/s3"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
