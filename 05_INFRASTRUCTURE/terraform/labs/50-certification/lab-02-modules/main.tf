terraform {
  required_version = ">= 1.10.0"
}

variable "service" {
  type    = string
  default = "catalog"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,20}$", var.service))
    error_message = "service must be lowercase letters/numbers/hyphens (2-21 chars)."
  }
}

module "naming" {
  source      = "../modules/naming"
  project     = "ecommerce"
  service     = var.service
  environment = "lab"
}

output "module_message" {
  value = module.naming.full_name
}
