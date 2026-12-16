variable "project" {
  description = "Project prefix."
  type        = string
  default     = "ecommerce"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,20}$", var.project))
    error_message = "project must be lowercase letters/numbers/hyphens."
  }
}

variable "service" {
  description = "Service name."
  type        = string
}

variable "environment" {
  description = "Environment suffix."
  type        = string
  default     = "dev"
}
