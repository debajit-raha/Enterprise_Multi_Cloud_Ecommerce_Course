# network Terraform module (reference 49 documentation)

## Purpose
Private-by-default VPC with two public and two private subnets, IGW, optional NAT/EIP, private route tables, S3/DynamoDB gateway endpoints, optional interface endpoints and VPC flow logs.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_account_id, aws_region, vpc_cidr, availability_zones, public/private subnet CIDRs, enable_nat_gateway (default false), single_nat_gateway, enable_interface_endpoints (default false), interface_endpoint_services, enable_flow_logs, flow_logs_retention_days, flow_logs_kms_key_arn, tags.

## Outputs (summary)
vpc_id, vpc_cidr, public/private subnet IDs, route table IDs, IGW/NAT/EIP IDs, S3/DynamoDB/interface endpoint IDs, vpc endpoint SG ID, flow log group name/ARN, NAT/interface counts, public/private map_public_ip_on_launch flags.

## Security and cost notes
Both public and private subnets set map_public_ip_on_launch=false; private subnets route to NAT only when explicitly enabled; S3/DynamoDB gateway endpoints are always created; flow logs default ON with KMS; interface endpoint SG allows 443 only from VPC CIDR and egress none.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/network"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
