variable "aws_region" {
  description = "Approved AWS region for the isolated HashiCorp ecosystem test root."
  type        = string
  default     = "us-east-1"
  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region))
    error_message = "aws_region must be a valid AWS region name."
  }
}

variable "vpc_id" {
  description = "Synthetic isolated lab VPC ID used only for offline plan tests."
  type        = string
  default     = "vpc-0123456789abcdef0"
  validation {
    condition     = can(regex("^vpc-[0-9a-f]{8,17}$", var.vpc_id))
    error_message = "vpc_id must be a vpc-* identifier."
  }
}

variable "private_subnet_ids" {
  description = "Synthetic private subnet IDs used only for offline plan tests."
  type        = list(string)
  default     = ["subnet-0123456789abcdef0", "subnet-0123456789abcdef1"]
  validation {
    condition     = length(var.private_subnet_ids) >= 1 && alltrue([for id in var.private_subnet_ids : can(regex("^subnet-[0-9a-f]{8,17}$", id))])
    error_message = "private_subnet_ids must contain subnet-* IDs."
  }
}

variable "allowed_cidr_blocks" {
  description = "Private CIDRs allowed to reach lab listeners; 0.0.0.0/0 forbidden."
  type        = list(string)
  default     = ["10.20.0.0/16"]
  validation {
    condition     = length(var.allowed_cidr_blocks) >= 1 && alltrue([for cidr in var.allowed_cidr_blocks : cidr != "0.0.0.0/0" && can(cidrhost(cidr, 0))])
    error_message = "allowed_cidr_blocks must be explicit private CIDRs and must not include 0.0.0.0/0."
  }
}

variable "ami_id" {
  description = "Synthetic Packer-built immutable AMI ID for offline plan tests."
  type        = string
  default     = "ami-0123456789abcdef0"
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.ami_id))
    error_message = "ami_id must be an ami-* identifier."
  }
}

variable "source_ami_id" {
  description = "Synthetic pinned source AMI ID for offline plan tests."
  type        = string
  default     = "ami-0fedcba9876543210"
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.source_ami_id))
    error_message = "source_ami_id must be an ami-* identifier."
  }
}

variable "kms_key_arn" {
  description = "Synthetic approved KMS key ARN for offline plan tests."
  type        = string
  default     = "arn:aws:kms:us-east-1:111122223333:key/00000000-0000-0000-0000-000000000001"
  validation {
    condition     = can(regex("^arn:aws:kms:[a-z0-9-]+:[0-9]{12}:key/[A-Za-z0-9-]+$", var.kms_key_arn))
    error_message = "kms_key_arn must be a KMS key ARN."
  }
}

variable "base_image_checksum" {
  description = "Pinned base image checksum for the Packer image contract."
  type        = string
  default     = "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.base_image_checksum))
    error_message = "base_image_checksum must be sha256:<64 hex>."
  }
}

variable "packer_plugin_version" {
  description = "Exact pinned Packer amazon plugin version."
  type        = string
  default     = "= 1.8.4"
  validation {
    condition     = can(regex("^= [0-9]+\\.[0-9]+\\.[0-9]+$", var.packer_plugin_version))
    error_message = "packer_plugin_version must pin one exact version like '= 1.8.4'."
  }
}

variable "packer_scan_result" {
  description = "Approved AMI scan result for the image contract."
  type        = string
  default     = "PASS"
  validation {
    condition     = contains(["PASS", "FAIL"], var.packer_scan_result)
    error_message = "packer_scan_result must be PASS or FAIL."
  }
}

variable "packer_target_workload" {
  description = "Packer target must be EC2 only, never Fargate container images."
  type        = string
  default     = "ec2"
  validation {
    condition     = contains(["ec2"], var.packer_target_workload)
    error_message = "packer_target_workload must be ec2; Packer never builds Fargate images."
  }
}

variable "consul_server_count" {
  description = "Consul server count for the isolated comparison lab (1 cost-safe default, up to 3)."
  type        = number
  default     = 1
  validation {
    condition     = var.consul_server_count >= 1 && var.consul_server_count <= 3 && floor(var.consul_server_count) == var.consul_server_count
    error_message = "consul_server_count must be an integer between 1 and 3."
  }
}

variable "enable_connect" {
  description = "Optional Consul Connect/mTLS configuration flag; runtime verification required."
  type        = bool
  default     = false
}

variable "approved_consul_version" {
  description = "Approved Consul version candidate baked into the Packer AMI; verify official compatibility before apply."
  type        = string
  default     = "1.20.1"
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_consul_version))
    error_message = "approved_consul_version must be a semantic version."
  }
}

variable "approved_boundary_version" {
  description = "Approved Boundary version candidate baked into the Packer AMI; verify official compatibility before apply."
  type        = string
  default     = "0.19.0"
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_boundary_version))
    error_message = "approved_boundary_version must be a semantic version."
  }
}

variable "approved_nomad_version" {
  description = "Approved Nomad version candidate baked into the Packer AMI; verify official compatibility before apply."
  type        = string
  default     = "1.10.0"
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_nomad_version))
    error_message = "approved_nomad_version must be a semantic version."
  }
}

variable "vault_addr" {
  description = "Approved HTTPS Vault address used by Boundary credential brokering (no token embedded)."
  type        = string
  default     = "https://vault.ecom.internal:8200"
  validation {
    condition     = can(regex("^https://[A-Za-z0-9.-]+(:[0-9]{2,5})?$", var.vault_addr))
    error_message = "vault_addr must be an HTTPS URL."
  }
}

variable "vault_role" {
  description = "Approved Vault role/AppRole name for Boundary credential brokering."
  type        = string
  default     = "boundary-credential-broker"
  validation {
    condition     = can(regex("^[A-Za-z0-9._-]{3,64}$", var.vault_role))
    error_message = "vault_role must be a bounded role name."
  }
}

variable "nomad_primary_runtime" {
  description = "Primary runtime must remain ECS Fargate; Nomad is comparison-only."
  type        = string
  default     = "ecs-fargate"
  validation {
    condition     = var.nomad_primary_runtime == "ecs-fargate"
    error_message = "nomad_primary_runtime must remain ecs-fargate; changing runtime requires a new ADR."
  }
}
