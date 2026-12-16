# security-groups Terraform module (reference 49 documentation)

## Purpose
Security groups and explicit rule resources for public ALB, private internal ALB, ECS service tasks and RDS PostgreSQL without cyclic SG references.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, vpc_id, vpc_cidr, alb_https_ingress_cidrs, alb_http_redirect_enabled, service_port, tags.

## Outputs (summary)
alb_security_group_id, internal_alb_security_group_id, ecs_service_security_group_id, rds_security_group_id, alb_https_ingress_cidrs, alb_http_redirect_enabled, service_port.

## Security and cost notes
ALB 443/80 only from approved edge CIDRs; internal ALB HTTP 80 only from VPC CIDR; ECS 8080 only from ALB SGs; ECS egress 5432 to RDS SG and 443; RDS 5432 only from ECS SG, no public CIDR/egress.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/security-groups"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
