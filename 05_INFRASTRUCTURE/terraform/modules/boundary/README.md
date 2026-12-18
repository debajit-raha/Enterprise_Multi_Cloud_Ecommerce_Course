# boundary Terraform module (reference 58)

## Purpose
Advanced, opt-in Boundary controller/worker EC2 lab module for privileged operator access with Vault-backed credential brokering. It is not on the application request path, does not replace OIDC/JWT application authentication, and is not part of the primary ECS Fargate runtime. It is only an isolated teaching/comparison lab.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (environment root lockfile pins exact provider).
- Packer-built immutable AMI containing approved Boundary controller/worker binaries (`ami_id`), existing private VPC/subnets, approved private operator CIDRs and approved HTTPS Vault address/role.
- No Vault token/database password is a module input or embedded in Terraform/templates; runtime secrets come from approved secret manager/instance identity. Official Boundary version/syntax and Vault brokering must be verified in approved lab (COMP-01 HC-06).
- Common tags required: `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`.

## Inputs
`name_prefix`, `aws_region`, `vpc_id`, `private_subnet_ids`, `allowed_cidr_blocks`, `ami_id`, `approved_boundary_version`, `controller_count` (1-2, default 1), `worker_count` (1-2, default 1), `instance_type` (`t3.micro` default allowlist), `root_volume_size_gb` (8-50), `vault_addr` (HTTPS URL), `vault_role`, `tags`.

## Outputs
`security_group_id`, `controller_instance_ids`, `worker_instance_ids`, `controller_count`, `worker_count`, `instance_profile_name`, `approved_boundary_version`, `vault_addr`, `vault_role`, `credential_broker_mode`, `application_auth_replaced` (always false), `vault_broker_contract_id`.

## Security and cost notes
- Security group uses explicit rules only from approved private CIDRs (no `0.0.0.0/0` validation) for ports 9200/9201/9202/9203; private egress 443/5432 only to approved CIDRs via endpoints/NAT.
- Instances are private (no public IP), IMDSv2 required, encrypted gp3 root volumes, SSM core instance profile; no SSH/ingress exposure.
- User data writes Boundary config with `BOUNDARY_DATABASE_URL` and `BOUNDARY_VAULT_TOKEN` loaded from runtime environment references, never literal secrets; controller/worker counts bounded; Vault broker contract requires HTTPS Vault address and bounded role.
- Boundary controller database can bill if left running; run time-boxed typed teardown to destroy Boundary nodes/load balancers/database/secrets and run residual check; expiry/time-box mandatory; never claim zero cost.
- No Boundary binary, Vault brokering, controller/worker database, KMS root key or cloud apply executed in offline validation; real session/authorization/audit tests remain NOT EXECUTED until approved lab.

## Usage
Call only from an approved advanced isolated lab root with disposable synthetic inputs; run `terraform fmt -check -recursive`, `init -backend=false`, `validate`, `test` with `mock_provider "aws" {}`, policy/secret scans and explicit human plan/apply approval. Do not deploy to production/shared accounts or use as application SSO.
