# consul Terraform module (reference 58)

## Purpose
Private EC2-hosted Consul server lab module for discovery, health checks, non-secret KV/config and optional Connect mesh flag. It is a comparison/teaching component, not a replacement for the primary ECS Fargate runtime and not a secret store (Vault remains the only secret manager).

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (environment root lockfile pins exact provider).
- A Packer-built immutable AMI containing the approved Consul binary, provided by `ami_id`; this module never installs binaries at plan time.
- Existing private VPC/subnets; public IP association is hard-disabled; no NAT/endpoint creation is performed here.
- Common tags required: `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`.

## Inputs
`name_prefix`, `aws_region`, `vpc_id`, `private_subnet_ids`, `allowed_cidr_blocks`, `ami_id`, `approved_consul_version`, `instance_type` (`t3.micro` default allowlist), `server_count` (1-3, default 3), `root_volume_size_gb` (8-50), `enable_connect` (default false), `tags`.

## Outputs
`security_group_id`, `instance_ids`, `private_ips`, `instance_profile_name`, `server_count`, `approved_consul_version`, `connect_enabled`, `mesh_mtls_mode`, `non_secret_kv_allowed`, `listener_ports`.

## Security and cost notes
- Security group has no inline ingress/egress blocks; explicit rule resources allow only approved private CIDRs (no `0.0.0.0/0` validation), Consul ports 8300/8301/8302/8500/8600 and private egress 443/53.
- EC2 instances are in private subnets with `associate_public_ip_address = false`, IMDSv2 required (`http_tokens = "required"`), encrypted gp3 root volume and SSM core instance profile for operator access without public SSH.
- Consul config enables ACL default-deny and disables local script checks; no ACL bootstrap token, gossip encryption key or other secret is embedded in user_data/Terraform state. Approved secrets must come from the approved secret manager at lab apply time.
- Consul KV must contain non-secret config/feature flags only; never store Vault tokens/passwords/keys. Consul Connect/mTLS is optional and requires runtime verification; no secret/cloud claim is made by offline tests.
- Cost: running Consul servers/volumes/EIPs/NAT/endpoints can bill hourly; module is opt-in/not called by `aws-dev` root; use time-boxed expiry tags, teardown and residual check; never claim zero cost.
- No Consul binary start, ACL bootstrap, service discovery, Connect mTLS or cloud apply executed in offline validation; runtime behavior remains NOT EXECUTED until an approved lab.

## Usage
Call from an approved isolated lab root (see `labs/58-hashicorp-ecosystem/`) with synthetic/disposable inputs, run `terraform fmt -check -recursive`, `init -backend=false`, `validate`, `test` with `mock_provider "aws" {}`, policy/secret scans and human plan/apply approval. Never apply to shared/production accounts.
