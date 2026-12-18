# nomad-lab Terraform module (reference 58)

## Purpose
Small, opt-in Nomad server/client comparison lab for teaching scheduling/placement concepts. ECS Fargate remains the primary platform runtime; adopting Nomad would require a new ADR and deployment rewrite. This module creates only isolated private EC2 instances/security group/IAM profile and enforces comparison-only guardrails.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (environment root lockfile pins exact provider).
- Packer-built immutable AMI containing approved Nomad binary (`ami_id`), existing private VPC/subnets, approved private CIDRs, approved Nomad version; official Nomad compatibility verified before apply.
- Common tags required: `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`.

## Inputs
`name_prefix`, `aws_region`, `vpc_id`, `private_subnet_ids`, `allowed_cidr_blocks`, `ami_id`, `approved_nomad_version`, `server_count` (1-3, default 1), `client_count` (0-3, default 1), `instance_type` (`t3.micro` default allowlist), `root_volume_size_gb` (8-50), `primary_runtime` (must remain `ecs-fargate`), `comparison_only` (must remain true), `tags`.

## Outputs
`security_group_id`, `server_instance_ids`, `client_instance_ids`, `server_count`, `client_count`, `instance_profile_name`, `approved_nomad_version`, `primary_runtime`, `comparison_only`, `comparison_contract_id`.

## Security and cost notes
- Security group uses explicit rules only from approved private CIDRs (no `0.0.0.0/0` validation) for Nomad HTTP/RPC/Serf 4646/4647/4648 TCP/UDP; private HTTPS egress 443 only to approved CIDRs via endpoints/NAT.
- Instances are private (no public IP), IMDSv2 required, encrypted gp3 root volumes, SSM core instance profile; no public SSH/ingress.
- Nomad config enables ACL and disables hostname telemetry, contains no ACL bootstrap token/TLS key/secret; runtime secrets must come from approved secret manager/identity. Comparison-only tags and preconditions keep ECS Fargate primary.
- Nomad server/client EC2/volumes can bill hourly; keep counts bounded/time-boxed, teardown and residual check mandatory, never claim zero cost.
- No Nomad binary/job startup, client registration, workload scheduling, ACL token bootstrap or cloud apply executed in offline validation; runtime behavior remains NOT EXECUTED until approved lab.

## Usage
Call only from an approved isolated comparison lab root (e.g., `labs/58-hashicorp-ecosystem/`) with synthetic/disposable inputs; run `terraform fmt -check -recursive`, `init -backend=false`, `validate`, `test` with `mock_provider "aws" {}`, policy/secret scans and human plan/apply approval. Never make Nomad the primary runtime through this module.
