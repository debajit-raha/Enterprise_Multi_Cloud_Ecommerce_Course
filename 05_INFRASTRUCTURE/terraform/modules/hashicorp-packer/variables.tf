variable "name_prefix" {
  description = "Unique prefix for Packer builder IAM resources."
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9-]{2,48}[a-z0-9]$", var.name_prefix))
    error_message = "name_prefix must be 4-50 lowercase alphanumeric/hyphen characters."
  }
}

variable "aws_region" {
  description = "Approved AWS region for the Packer AMI pipeline."
  type        = string
  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]+-[0-9]$", var.aws_region))
    error_message = "aws_region must be a valid AWS region name."
  }
}

variable "kms_key_arn" {
  description = "Approved KMS key ARN used to encrypt Packer EBS snapshots/AMIs."
  type        = string
  validation {
    condition     = can(regex("^arn:aws:kms:[a-z0-9-]+:[0-9]{12}:key/[A-Za-z0-9-]+$", var.kms_key_arn))
    error_message = "kms_key_arn must be an approved AWS KMS key ARN."
  }
}

variable "ami_id" {
  description = "Immutable AMI ID produced by the approved Packer build."
  type        = string
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.ami_id))
    error_message = "ami_id must be an immutable ami-* identifier produced by Packer."
  }
}

variable "source_ami_id" {
  description = "Pinned base/source AMI ID before Packer hardening."
  type        = string
  validation {
    condition     = can(regex("^ami-[0-9a-f]{8,17}$", var.source_ami_id))
    error_message = "source_ami_id must be an ami-* identifier."
  }
}

variable "base_image_checksum" {
  description = "SHA-256 checksum of the approved base image or source artifact."
  type        = string
  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.base_image_checksum))
    error_message = "base_image_checksum must be sha256:<64 lowercase hex>."
  }
}

variable "packer_plugin_version" {
  description = "Exact pinned Packer amazon plugin version (for example '= 1.8.4')."
  type        = string
  validation {
    condition     = can(regex("^= [0-9]+\\.[0-9]+\\.[0-9]+$", var.packer_plugin_version))
    error_message = "packer_plugin_version must pin one exact version like '= 1.8.4'."
  }
}

variable "scan_result" {
  description = "Result of the approved AMI/image security/compliance scan."
  type        = string
  validation {
    condition     = contains(["PASS", "FAIL"], var.scan_result)
    error_message = "scan_result must be PASS or FAIL."
  }
}

variable "target_workload" {
  description = "Packer builds immutable EC2 AMIs only; ECS Fargate container images are out of scope."
  type        = string
  default     = "ec2"
  validation {
    condition     = contains(["ec2"], var.target_workload)
    error_message = "target_workload must be ec2; Packer must not be used to build ECS Fargate images."
  }
}

variable "image_tags" {
  description = "Additional labels/tags applied to the built AMI and recorded in the image contract."
  type        = map(string)
  default     = {}
  validation {
    condition     = alltrue([for key, value in var.image_tags : can(regex("^[A-Za-z][A-Za-z0-9_.:/-]{0,127}$", key)) && length(trimspace(value)) <= 256])
    error_message = "image_tags must use bounded tag keys and values."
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
