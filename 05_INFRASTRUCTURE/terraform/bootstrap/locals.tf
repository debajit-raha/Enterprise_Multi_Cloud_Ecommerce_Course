locals {
  name_prefix       = "${var.project}-${var.environment}"
  state_bucket_name = var.state_bucket_name != "" ? var.state_bucket_name : lower("${var.project}-${var.environment}-tfstate-${var.aws_account_id}")
  common_tags = {
    env         = var.environment
    owner       = var.owner
    purpose     = "terraform-state-bootstrap"
    expiry      = var.expiry
    iac-owner   = "terraform"
    data-class  = var.data_class
    cost-center = var.cost_center
  }
}
