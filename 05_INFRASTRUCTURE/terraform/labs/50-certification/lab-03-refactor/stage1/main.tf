terraform {
  required_version = ">= 1.10.0"
}

module "old" {
  source      = "../../modules/naming"
  project     = "ecommerce"
  service     = "order"
  environment = "dev"
}

output "full_name" {
  value = module.old.full_name
}
