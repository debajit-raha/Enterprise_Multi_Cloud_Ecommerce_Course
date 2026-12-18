variable "name_prefix" {
  description = "Unique prefix for Nomad comparison lab resources."
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{2,48}[a-z0-9]$", var.name_prefix))
    error_message = "name_prefix must be 4-50 lowercase alphanumeric/hyphen characters."
  }
}

variable "aws_region" {
  description = "Approved AWS region for the Nomad comparison lab."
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
  description = "Private subnet IDs for Nomad server/client instances."
  type        = list(string)
  validation {
    condition     = length(var.private_subnet_ids) >= 1 && alltrue([for id in var.private_subnet_ids : can(regex("^subnet-[0-9a-f]{8,17}$", id))])
    error_message = "private_subnet_ids must contain existing subnet-* IDs."
  }
}

variable "allowed_cidr_blocks" {
  description = "Private CIDRs allowed to reach Nomad HTTP/RPC/Serf ports; 0.0.0.0/0 forbidden."
  type        = list(string)
  validation {
    condition     = length(var.allowed_cidr_blocks) >= 1 && alltrue([for cidr in var.allowed_cidr_blocks : cidr != "0.0.0.0/0" && can(cidrhost(cidr, 0))])
    error_message = "allowed_cidr_blocks must be explicit private CIDRs and must not include 0.0.0.0/0."
  }
}

variable "ami_id" {
  description = "Packer-built immutable AMI ID containing approved Nomad binary."
  type        = string
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.ami_id))
    error_message = "ami_id must be an immutable ami-* identifier built by the approved Packer pipeline."
  }
}

variable "approved_nomad_version" {
  description = "Approved Nomad binary version baked into the AMI; verify official compatibility before apply."
  type        = string
  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.approved_nomad_version))
    error_message = "approved_nomad_version must be a semantic version like 1.10.0."
  }
}

variable "server_count" {
  description = "Nomad server count for comparison lab (bounded 1-3)."
  type        = number
  default     = 1
  validation {
    condition     = var.server_count >= 1 && var.server_count <= 3 && floor(var.server_count) == var.server_count
    error_message = "server_count must be an integer between 1 and 3."
  }
}

variable "client_count" {
  description = "Nomad client count for comparison lab (bounded 0-3)."
  type        = number
  default     = 1
  validation {
    condition     = var.client_count >= 0 && var.client_count <= 3 && floor(var.client_count) == var.client_count
    error_message = "client_count must be an integer between 0 and 3."
  }
}

variable "instance_type" {
  description = "Cost-guarded Nomad instance type."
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

variable "primary_runtime" {
  description = "Primary runtime must remain ECS Fargate; Nomad is comparison-only."
  type        = string
  default     = "ecs-fargate"
  validation {
    condition     = var.primary_runtime == "ecs-fargate"
    error_message = "primary_runtime must remain ecs-fargate; adopting Nomad requires a new ADR."
  }
}

variable "comparison_only" {
  description = "Nomad is comparison-only and must never be enabled as the primary platform runtime."
  type        = bool
  default     = true
  validation {
    condition     = var.comparison_only == true
    error_message = "comparison_only must remain true; Nomad is a comparison lab only."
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
