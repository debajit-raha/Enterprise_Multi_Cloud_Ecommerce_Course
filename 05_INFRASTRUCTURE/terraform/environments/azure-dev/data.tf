resource "azurerm_storage_account" "this" {
  name                              = local.storage_name
  resource_group_name               = azurerm_resource_group.this.name
  location                          = azurerm_resource_group.this.location
  account_tier                      = "Standard"
  account_replication_type          = "LRS"
  account_kind                      = "StorageV2"
  min_tls_version                   = local.guardrails.storage_min_tls_version
  https_traffic_only_enabled        = local.guardrails.storage_https_only
  public_network_access             = local.guardrails.storage_public_network_access
  allow_nested_items_to_be_public   = false
  shared_access_key_enabled         = local.guardrails.storage_shared_access_key_enabled
  default_to_oauth_authentication   = true
  local_user_enabled                = false
  cross_tenant_replication_enabled  = false
  infrastructure_encryption_enabled = true
  tags                              = local.common_tags

  blob_properties {
    versioning_enabled            = true
    change_feed_enabled           = true
    change_feed_retention_in_days = var.blob_retention_days

    container_delete_retention_policy {
      days = 7
    }

    delete_retention_policy {
      days = 7
    }
  }

  network_rules {
    default_action = "Deny"
    bypass         = ["None"]
  }
}

resource "azurerm_storage_container" "invoice_documents" {
  name                  = "invoice-documents"
  storage_account_id    = azurerm_storage_account.this.id
  container_access_type = "private"
}

resource "azurerm_storage_container" "audit_archive" {
  name                  = "audit-archive"
  storage_account_id    = azurerm_storage_account.this.id
  container_access_type = "private"
}

resource "azurerm_storage_management_policy" "disposable_lifecycle" {
  storage_account_id = azurerm_storage_account.this.id

  rule {
    name    = "expire-disposable-object-versions"
    enabled = true

    filters {
      prefix_match = ["invoices/", "quarantine/", "audit/"]
      blob_types   = ["blockBlob"]
    }

    actions {
      base_blob {
        delete_after_days_since_modification_greater_than = var.blob_retention_days
      }

      snapshot {
        delete_after_days_since_creation_greater_than = var.blob_retention_days
      }

      version {
        delete_after_days_since_creation = var.blob_retention_days
      }
    }
  }
}

resource "azurerm_postgresql_flexible_server" "this" {
  name                          = "psql-${local.name_prefix}"
  resource_group_name           = azurerm_resource_group.this.name
  location                      = azurerm_resource_group.this.location
  version                       = var.postgres_version
  sku_name                      = var.postgres_sku_name
  storage_mb                    = var.postgres_storage_mb
  auto_grow_enabled             = false
  backup_retention_days         = 7
  geo_redundant_backup_enabled  = false
  public_network_access_enabled = local.guardrails.postgres_public_network_access_enabled
  delegated_subnet_id           = azurerm_subnet.postgres.id
  private_dns_zone_id           = azurerm_private_dns_zone.postgres.id
  zone                          = "1"
  tags                          = local.common_tags

  identity {
    type = "SystemAssigned"
  }

  authentication {
    active_directory_auth_enabled = local.guardrails.postgres_entra_auth_enabled
    password_auth_enabled         = local.guardrails.postgres_password_auth_enabled
    tenant_id                     = var.tenant_id
  }
}

resource "azurerm_postgresql_flexible_server_active_directory_administrator" "this" {
  resource_group_name = azurerm_resource_group.this.name
  server_name         = azurerm_postgresql_flexible_server.this.name
  tenant_id           = var.tenant_id
  object_id           = var.postgres_admin_object_id
  principal_name      = var.postgres_admin_principal_name
  principal_type      = var.postgres_admin_principal_type
}

resource "azurerm_postgresql_flexible_server_database" "service" {
  for_each  = toset(var.database_names)
  server_id = azurerm_postgresql_flexible_server.this.id
  name      = each.value
  charset   = "UTF8"
}
