variable "name_prefix" {
  description = "Unique prefix for isolated Boundary lab resources."
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{2,48}[a-z0-9]$", var.name_prefix))
    error_message = "name_prefix must be 4-50 lowercase alphanumeric/hyphen characters."
  }
}

variable "aws_region" {
  description = "Approved AWS region for the Boundary operator-access lab."
  type        = string
  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region))
    error_message = "aws_region must be a valid AWS region name."
  }
}

variable "vpc_id" {
  description = "Existing isolated lab VPC ID; no VPC is created or shared implicitly."
  type        = string
  validation {
    condition     = can(regex("^vpc-[0-9a-f]{8,17}$", var.vpc_id))
    error_message = "vpc_id must be an existing vpc-* identifier."
  }
}

variable "private_subnet_ids" {
  description = "Private subnet IDs for Boundary controller/worker instances."
  type        = list(string)
  validation {
    condition     = length(var.private_subnet_ids) >= 1 && alltrue([for id in var.private_subnet_ids : can(regex("^subnet-[0-9a-f]{8,17}$", id))])
    error_message = "private_subnet_ids must contain existing subnet-* IDs."
  }
}

variable "allowed_cidr_blocks" {
  description = "Private operator/admin CIDRs allowed to reach Boundary listeners; 0.0.0.0/0 forbidden."
  type        = list(string)
  validation {
    condition     = length(var.allowed_cidr_blocks) >= 1 && alltrue([for cidr in var.allowed_cidr_blocks : cidr != "0.0.0.0/0" && can(cidrhost(cidr, 0))])
    error_message = "allowed_cidr_blocks must be explicit private CIDRs and must not include 0.0.0.0/0."
  }
}

variable "ami_id" {
  description = "Packer-built immutable AMI ID containing approved Boundary controller/worker binaries."
  type        = string
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.ami_id))
    error_message = "ami_id must be an immutable ami-* identifier built by the approved Packer pipeline."
  }
}

variable "approved_boundary_version" {
  description = "Approved Boundary binary version baked into the AMI; verify official compatibility before apply."
  type        = string
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_boundary_version))
    error_message = "approved_boundary_version must be a semantic version like 0.19.0."
  }
}

variable "controller_count" {
  description = "Boundary controller count (advanced lab: one active controller for cost-safe teaching)."
  type        = number
  default     = 1
  validation {
    condition     = var.controller_count >= 1 && var.controller_count <= 2 && floor(var.controller_count) == var.controller_count
    error_message = "controller_count must be 1 or 2."
  }
}

variable "worker_count" {
  description = "Boundary worker count."
  type        = number
  default     = 1
  validation {
    condition     = var.worker_count >= 1 && var.worker_count <= 2 && floor(var.worker_count) == var.worker_count
    error_message = "worker_count must be 1 or 2."
  }
}

variable "instance_type" {
  description = "Cost-guarded Boundary instance type."
  type        = string
  default     = "t3.micro"
  validation {
    condition     = contains(["t3.micro", "t3.small"], var.instance_type)
    error_message = "instance_type must be an approved small lab instance type."
  }
}

variable "root_volume_size_gb" {
  description = "Encrypted gp3 root volume size in GiB."
  type        = number
  default     = 20
  validation {
    condition     = var.root_volume_size_gb >= 8 && var.root_volume_size_gb <= 50
    error_message = "root_volume_size_gb must be between 8 and 50."
  }
}

variable "vault_addr" {
  description = "Approved HTTPS Vault address used for Boundary credential brokering (no token embedded)."
  type        = string
  validation {
    condition     = can(regex("^https://[A-Za-z0-9.-]+(:[0-9]{2,5})?$", var.vault_addr))
    error_message = "vault_addr must be an HTTPS URL; no credentials or query strings allowed."
  }
}

variable "vault_role" {
  description = "Approved Vault role/AppRole name used by Boundary for credential brokering."
  type        = string
  validation {
    condition     = can(regex("^[A-Za-z0-9._-]{3,64}$", var.vault_role))
    error_message = "vault_role must be a bounded role name."
  }
}

variable "tags" {
  description = "Required common tags: env, owner, purpose, expiry, iac-owner, data-class, cost-center."
  type        = map(string)
  validation {
    condition = alltrue([
      for key in ["env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"] :
      contains(keys(var.tags), key) && length(trimspace(var.tags[key])) > 0
    ])
    error_message = "tags must include non-empty env, owner, purpose, expiry, iac-owner, data-class and cost-center."
  }
}
