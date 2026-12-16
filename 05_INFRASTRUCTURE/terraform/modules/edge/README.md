# edge Terraform module (reference 49 documentation)

## Purpose
Optional full edge: HTTP API + VPC link v2 to internal ALB, Keycloak JWT authorizer, stage throttles/logs, WAF global and critical-route 429 rules, optional CloudFront CachingDisabled front door.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_account_id, aws_region, vpc_id, vpc_cidr, private_subnet_ids, kms_key_arn, internal_alb_listener_arn, enable_edge=false, enable_cloudfront=true, keycloak_issuer_uri, keycloak_audience, edge_required_scopes, API throttle rate/burst, WAF global/critical rate limits and window, critical_route_prefix (/v1/payments), enable_managed_common_rules, access_log_retention_days, tags.

## Outputs (summary)
edge_enabled, API id/endpoint/invoke URL, stage ARN, VPC link id, JWT authorizer id/type, route key/authorization type, health route auth, throttle limits, WAF ACL ARN/rate/response code/custom body key, critical route prefix/limit, CloudFront enabled/distribution id/domain.

## Security and cost notes
API route ANY /v1/{proxy+} requires JWT; /health NONE; VPC link private subnets; WAF rate rules return HTTP 429 JSON rate_limited for global and critical payment path; CloudFront HTTPS-only origin/viewers with CachingDisabled; no public ALB required.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/edge"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
