locals {
  name_prefix = "tf-${var.environment}"
  common_tags = {
    env         = var.environment
    owner       = var.owner
    purpose     = "${var.project}-aws-dev-lab"
    expiry      = var.expiry
    iac-owner   = "terraform"
    data-class  = var.data_class
    cost-center = var.cost_center
  }
}

locals {
  runtime_any_alb_enabled = var.enable_runtime && (var.enable_internal_alb || var.enable_public_alb)
  runtime_alb_arn_suffix = !local.runtime_any_alb_enabled ? "" : (
    var.enable_internal_alb
    ? try(one(module.ingress[*].internal_alb_arn_suffix), "")
    : try(one(module.ingress[*].public_alb_arn_suffix), "")
  )
  runtime_attach_load_balancer = local.runtime_any_alb_enabled
}
