# Packer HCL2 template for reference 59 immutable HashiCorp component AMIs.
# Scope: Consul/Boundary/Nomad EC2-hosted lab servers only. Never use Packer for ECS Fargate container images.
# Cloud Vault remains approval-gated per reference 43; Vault drills use the local lab only.
packer {
  required_plugins {
    amazon = {
      version = "= 1.8.4"
      source  = "github.com/hashicorp/amazon"
    }
  }
}

variable "aws_region" {
  type        = string
  description = "Approved disposable AWS region for builder and AMI."
}

variable "source_ami" {
  type        = string
  description = "Pinned base/source AMI ID approved for the disposable build."
}

variable "base_image_checksum" {
  type        = string
  description = "Pinned SHA-256 checksum of the approved base image/source artifact."
  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.base_image_checksum))
    error_message = "base_image_checksum must be sha256:<64 lowercase hex>."
  }
}

variable "consul_version" {
  type        = string
  default     = "1.20.1"
  description = "Candidate Consul version; verify official release notes/artifact checksum before an approved build."
}

variable "consul_sha256" {
  type        = string
  description = "Official SHA-256 checksum for the pinned Consul linux_amd64 archive."
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.consul_sha256))
    error_message = "consul_sha256 must be 64 lowercase hex characters."
  }
}

variable "boundary_version" {
  type        = string
  default     = "0.19.0"
  description = "Candidate Boundary version; verify official release notes/artifact checksum before an approved build."
}

variable "boundary_sha256" {
  type        = string
  description = "Official SHA-256 checksum for the pinned Boundary linux_amd64 archive."
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.boundary_sha256))
    error_message = "boundary_sha256 must be 64 lowercase hex characters."
  }
}

variable "nomad_version" {
  type        = string
  default     = "1.10.0"
  description = "Candidate Nomad version; verify official release notes/artifact checksum before an approved build."
}

variable "nomad_sha256" {
  type        = string
  description = "Official SHA-256 checksum for the pinned Nomad linux_amd64 archive."
  validation {
    condition     = can(regex("^[0-9a-f]{64}$", var.nomad_sha256))
    error_message = "nomad_sha256 must be 64 lowercase hex characters."
  }
}

variable "artifact_base_url" {
  type        = string
  default     = "https://releases.hashicorp.com"
  description = "Official HashiCorp release base URL verified before an approved build."
}

variable "kms_key_id" {
  type        = string
  description = "Approved KMS key ID/ARN for encrypted builder volumes and AMI snapshots."
}

variable "subnet_id" {
  type        = string
  description = "Approved private build subnet ID (no public IP association)."
}

variable "security_group_id" {
  type        = string
  description = "Approved temporary builder security group ID."
}

variable "builder_instance_profile" {
  type        = string
  description = "Least-privilege builder instance profile from the isolated Terraform module."
}

variable "ami_name_prefix" {
  type        = string
  description = "Unique immutable AMI name approved for the time-boxed certification lab; never a latest tag."
}

variable "environment" {
  type        = string
  default     = "aws-cert-lab"
  description = "Disposable lab environment tag."
}

variable "owner" {
  type        = string
  default     = "course-platform"
  description = "Owner tag."
}

variable "purpose" {
  type        = string
  default     = "hashicorp-certification-practice-lab"
  description = "Purpose tag."
}

variable "expiry" {
  type        = string
  default     = "2026-12-31"
  description = "Expiry/teardown date tag."
}

variable "iac_owner" {
  type        = string
  default     = "terraform-hashicorp-cert-lab"
  description = "IaC owner tag."
}

variable "data_class" {
  type        = string
  default     = "synthetic"
  description = "Data classification tag; synthetic lab data only."
}

variable "cost_center" {
  type        = string
  default     = "ecom-course"
  description = "Cost-center tag."
}

locals {
  common_tags = {
    env                 = var.environment
    owner               = var.owner
    purpose             = var.purpose
    expiry              = var.expiry
    iac-owner           = var.iac_owner
    data-class          = var.data_class
    cost-center         = var.cost_center
    track               = "hashicorp-certification-lab"
    image-kind          = "immutable-ec2-hashicorp-node"
    base-image-checksum = var.base_image_checksum
    consul-version      = var.consul_version
    boundary-version    = var.boundary_version
    nomad-version       = var.nomad_version
  }
}

source "amazon-ebs" "cert_node" {
  ami_name                    = var.ami_name_prefix
  instance_type               = "t3.micro"
  region                      = var.aws_region
  source_ami                  = var.source_ami
  ssh_username                = "ec2-user"
  subnet_id                   = var.subnet_id
  security_group_ids          = [var.security_group_id]
  associate_public_ip_address = false
  iam_instance_profile        = var.builder_instance_profile
  encrypt_boot                = true
  kms_key_id                  = var.kms_key_id
  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }
  tags            = local.common_tags
  run_tags        = local.common_tags
  run_volume_tags = local.common_tags
  snapshot_tags   = local.common_tags
}

build {
  sources = ["source.amazon-ebs.cert_node"]

  provisioner "shell" {
    inline = [
      "sudo timedatectl set-timezone UTC || true",
      "sudo mkdir -p /opt/hashicorp-cert-lab",
      "sudo chmod 0750 /opt/hashicorp-cert-lab",
      "test ! -e /home/ec2-user/.ssh/authorized_keys || sudo chmod 0600 /home/ec2-user/.ssh/authorized_keys"
    ]
  }

  provisioner "shell" {
    script = "install-cert-components.sh"
    environment_vars = [
      "CONSUL_VERSION=${var.consul_version}",
      "CONSUL_SHA256=${var.consul_sha256}",
      "BOUNDARY_VERSION=${var.boundary_version}",
      "BOUNDARY_SHA256=${var.boundary_sha256}",
      "NOMAD_VERSION=${var.nomad_version}",
      "NOMAD_SHA256=${var.nomad_sha256}",
      "ARTIFACT_BASE_URL=${var.artifact_base_url}"
    ]
  }

  post-processor "manifest" {
    output = "packer-manifest.json"
  }
}
