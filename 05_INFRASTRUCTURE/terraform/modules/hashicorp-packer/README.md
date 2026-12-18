# hashicorp-packer Terraform module (reference 58)

## Purpose
Terraform-owned Packer AMI pipeline inputs and guardrails for EC2-hosted HashiCorp components (e.g., Consul/Packer server images). Packer itself builds the immutable AMI outside Terraform; this module creates the least-privilege builder IAM role/profile, applies required AMI tags and enforces the image contract (pinned plugin/base checksum/scan PASS/target EC2 only). It never builds ECS Fargate container images.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (environment root lockfile pins exact provider).
- Packer binary and `amazon` plugin are not installed by this module; approved build runs use `packer init` with pinned plugin `= 1.8.4` (template in `platform/hashicorp-ecosystem/packer/`), a pinned source AMI/checksum, official SHA-256 archive checksums for Consul/Boundary/Nomad, approved KMS key and scan result PASS. The Packer template uploads `install-components.sh` to verify those checksums and install binaries plus systemd units; no real Packer build was executed locally.
- Existing approved private build subnet/security group and KMS key ARN; no credentials stored in module or template.
- Common tags required: `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`.

## Inputs
`name_prefix`, `aws_region`, `kms_key_arn`, `ami_id`, `source_ami_id`, `base_image_checksum` (`sha256:`), `packer_plugin_version` (`= X.Y.Z`), `scan_result` (`PASS`/`FAIL`), `target_workload` (must be `ec2`), `image_tags`, `tags`.

## Outputs
`ami_id`, `source_ami_id`, `image_contract_id`, `builder_role_arn`, `builder_instance_profile_name`, `packer_plugin_version`, `base_image_checksum`, `scan_result`, `target_workload`, `fargate_image_build_allowed` (always false), `image_tags`.

## Security and cost notes
- Builder role is EC2-assumed with explicit EC2 image/snapshot/volume actions and KMS actions scoped to `kms_key_arn`; no `iam:*` or `Action = "*"`.
- Preconditions reject unchanged source AMI, failed scan, non-EC2/Fargate target, mutable plugin version; no Packer/AMI build is executed by Terraform plan/tests.
- AMI snapshots/volumes can bill after instances are gone; deregister AMIs and delete snapshots during teardown/residual check; expiry tags are mandatory; never claim zero cost.
- No cloud apply/AMI build/Packer plugin download, release-archive download, systemd unit execution or scan execution occurred in offline validation; real Packer/AMI build/scan/tags remain NOT EXECUTED until an approved disposable AWS lab. Verify plugin/base/AMI/checksum/scan before claims.

## Usage
Call from an approved isolated EC2 lab root (e.g., `labs/58-hashicorp-ecosystem/`) with Packer-produced `ami_id`, approved source AMI/KMS ARN and tags; run `terraform fmt -check -recursive`, `init -backend=false`, `validate`, `test` with `mock_provider "aws" {}`, policy/secret scans and human plan/apply approval. Never use Packer for Fargate task images.
