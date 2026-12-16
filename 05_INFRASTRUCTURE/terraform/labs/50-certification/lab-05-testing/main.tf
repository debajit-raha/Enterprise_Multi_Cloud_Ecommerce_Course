terraform {
  required_version = ">= 1.10.0"
}

variable "environment" {
  type    = string
  default = "dev"
  validation {
    condition     = contains(["dev", "test", "lab"], var.environment)
    error_message = "environment must be one of dev, test or lab."
  }
}

locals {
  message = "lab-${var.environment}"
}

resource "terraform_data" "message" {
  input = local.message
}

output "message" {
  value = terraform_data.message.output
}
