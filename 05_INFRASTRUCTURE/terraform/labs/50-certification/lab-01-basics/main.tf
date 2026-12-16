terraform {
  required_version = ">= 1.10.0"
}

locals {
  normalized_service = lower(trimspace(var.service))
  greeting           = "${var.greeting_prefix}-${local.normalized_service}"
  tags = {
    env       = var.environment
    owner     = "course-platform"
    iac-owner = "terraform"
  }
}

resource "terraform_data" "greeting" {
  input = {
    greeting = local.greeting
    env      = var.environment
    tags     = local.tags
  }

  lifecycle {
    precondition {
      condition     = length(local.greeting) <= 40
      error_message = "greeting must be 40 characters or fewer."
    }
  }
}
