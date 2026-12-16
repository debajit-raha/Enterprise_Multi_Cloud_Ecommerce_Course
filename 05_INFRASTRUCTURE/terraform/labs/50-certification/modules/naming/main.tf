terraform {
  required_version = ">= 1.10.0"
}

locals {
  full_name = upper("${var.project}-${var.service}-${var.environment}")
}

resource "terraform_data" "name" {
  input = local.full_name
}
