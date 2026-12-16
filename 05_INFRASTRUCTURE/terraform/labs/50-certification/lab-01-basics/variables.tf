variable "environment" {
  description = "Approved local lab environment name; 'prod' is deliberately rejected in this course lab."
  type        = string
  default     = "dev"
  validation {
    condition     = contains(["dev", "test", "lab"], var.environment)
    error_message = "environment must be one of dev, test or lab."
  }
}

variable "service" {
  description = "Service name used to build the local lab greeting."
  type        = string
  default     = "catalog"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,20}$", var.service))
    error_message = "service must be lowercase letters/numbers/hyphens (2-21 chars)."
  }
}

variable "greeting_prefix" {
  description = "Prefix combined with environment/service by locals."
  type        = string
  default     = "hello"
}
