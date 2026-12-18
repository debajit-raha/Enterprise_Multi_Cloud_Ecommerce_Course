locals {
  name_prefix = "tf-aws-dev-hc58"

  common_tags = {
    env         = "aws-dev"
    owner       = "course-platform"
    purpose     = "hashicorp-ecosystem-isolated-comparison-lab"
    expiry      = "2026-12-31"
    iac-owner   = "terraform-hashicorp-lab"
    data-class  = "synthetic"
    cost-center = "ecom-course"
    track       = "hashicorp-ecosystem-isolated-lab"
  }
}

module "packer" {
  source                = "../../modules/hashicorp-packer"
  name_prefix           = local.name_prefix
  aws_region            = var.aws_region
  kms_key_arn           = var.kms_key_arn
  ami_id                = var.ami_id
  source_ami_id         = var.source_ami_id
  base_image_checksum   = var.base_image_checksum
  packer_plugin_version = var.packer_plugin_version
  scan_result           = var.packer_scan_result
  target_workload       = var.packer_target_workload
  image_tags = {
    "ecom.lab/component" = "ec2-hosted-hashicorp-servers"
  }
  tags = local.common_tags
}

module "consul" {
  source                  = "../../modules/consul"
  name_prefix             = local.name_prefix
  aws_region              = var.aws_region
  vpc_id                  = var.vpc_id
  private_subnet_ids      = var.private_subnet_ids
  allowed_cidr_blocks     = var.allowed_cidr_blocks
  ami_id                  = var.ami_id
  approved_consul_version = var.approved_consul_version
  server_count            = var.consul_server_count
  enable_connect          = var.enable_connect
  tags                    = local.common_tags
}

module "boundary" {
  source                    = "../../modules/boundary"
  name_prefix               = local.name_prefix
  aws_region                = var.aws_region
  vpc_id                    = var.vpc_id
  private_subnet_ids        = var.private_subnet_ids
  allowed_cidr_blocks       = var.allowed_cidr_blocks
  ami_id                    = var.ami_id
  approved_boundary_version = var.approved_boundary_version
  controller_count          = 1
  worker_count              = 1
  vault_addr                = var.vault_addr
  vault_role                = var.vault_role
  tags                      = local.common_tags
}

module "nomad" {
  source                 = "../../modules/nomad-lab"
  name_prefix            = local.name_prefix
  aws_region             = var.aws_region
  vpc_id                 = var.vpc_id
  private_subnet_ids     = var.private_subnet_ids
  allowed_cidr_blocks    = var.allowed_cidr_blocks
  ami_id                 = var.ami_id
  approved_nomad_version = var.approved_nomad_version
  server_count           = 1
  client_count           = 1
  primary_runtime        = var.nomad_primary_runtime
  comparison_only        = true
  tags                   = local.common_tags
}
