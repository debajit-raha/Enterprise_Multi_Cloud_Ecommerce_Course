terraform {
  required_version = ">= 1.10.0"
}

moved {
  from = module.old
  to   = module.new
}

module "new" {
  source      = "../../modules/naming"
  project     = "ecommerce"
  service     = "order"
  environment = "dev"
}

output "full_name" {
  value = module.new.full_name
}
