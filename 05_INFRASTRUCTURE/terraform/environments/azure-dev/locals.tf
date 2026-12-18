locals {
  name_prefix  = "azpt-${var.environment}-${var.name_suffix}"
  storage_name = "${replace(local.name_prefix, "-", "")}st"
  app_services = toset(["catalog", "orders", "invoices", "audit"])

  common_tags = {
    env         = var.environment
    owner       = var.owner
    purpose     = "${var.project}-azure-portability-lab"
    expiry      = var.expiry
    iac-owner   = "terraform-azure"
    data-class  = var.data_class
    cost-center = var.cost_center
    track       = "azure-portability-disposable"
  }

  subnet_prefixes = {
    postgres          = cidrsubnet(var.vnet_cidr, 8, 1)
    private_endpoints = cidrsubnet(var.vnet_cidr, 8, 2)
    services          = cidrsubnet(var.vnet_cidr, 8, 3)
  }

  guardrails = {
    private_endpoint_count                 = 2
    private_dns_zone_count                 = 3
    metric_alert_count                     = 3
    managed_identity_count                 = length(local.app_services) + 1
    role_assignment_count                  = 9
    storage_public_network_access          = "Disabled"
    storage_shared_access_key_enabled      = false
    storage_https_only                     = true
    storage_min_tls_version                = "TLS1_2"
    servicebus_sku                         = "Premium"
    servicebus_public_network_access       = false
    servicebus_local_auth_enabled          = false
    servicebus_lock_duration               = "PT30S"
    servicebus_max_delivery_count          = 5
    postgres_public_network_access_enabled = false
    postgres_entra_auth_enabled            = true
    postgres_password_auth_enabled         = false
    monitoring_public_ingestion_enabled    = true
    blob_retention_days                    = var.blob_retention_days
    database_names                         = [for name in var.database_names : name]
  }
}
