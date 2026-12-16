# ingress Terraform module (reference 49 documentation)

## Purpose
Eight target groups with /health/live checks, private internal ALB, optional public ALB TLS13 minimal profile, routing by real controller prefixes and encrypted ALB access logs.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_account_id, aws_region, vpc_id, public/private subnet IDs, alb/internal ALB SG IDs, kms_key_arn, service_names, service_port, health_check_path, service_path_prefixes, enable_internal_alb=false, enable_public_alb=false, public_certificate_arn, public_tls_policy, enable_alb_access_logs=true, enable_deletion_protection=false, access_logs_retention_days, tags.

## Outputs (summary)
target_group_arns/suffixes, target_group_count, internal/public ALB ARN/suffix/DNS/listener/scheme/TLS policy, alb_access_logs_bucket/enabled, load_balancer_attachments_enabled, service_path_prefixes, listener rule counts.

## Security and cost notes
Internal ALB uses private subnets and scheme internal; public ALB requires approved ACM cert + TLS13 policy + HTTP->HTTPS redirect + drop invalid headers; access log bucket public access blocked, SSE-KMS, TLS-only; path rules match service controller prefixes (/v1/products*.../v1/analytics*) without path rewrite.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/ingress"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
