resource "azurerm_user_assigned_identity" "service" {
  for_each            = local.app_services
  name                = "id-${local.name_prefix}-${each.key}"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.common_tags
}

resource "azurerm_user_assigned_identity" "deployment" {
  name                = "id-${local.name_prefix}-deployment"
  location            = azurerm_resource_group.this.location
  resource_group_name = azurerm_resource_group.this.name
  tags                = local.common_tags
}

resource "azurerm_federated_identity_credential" "deployment" {
  name                      = "fic-${local.name_prefix}-github"
  user_assigned_identity_id = azurerm_user_assigned_identity.deployment.id
  issuer                    = "https://token.actions.githubusercontent.com"
  subject                   = var.github_oidc_subject
  audience                  = ["api://AzureADTokenExchange"]
}

resource "azurerm_role_assignment" "catalog_metrics_publisher" {
  scope                            = azurerm_application_insights.this.id
  role_definition_name             = "Monitoring Metrics Publisher"
  principal_id                     = azurerm_user_assigned_identity.service["catalog"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "orders_servicebus_sender" {
  scope                            = azurerm_servicebus_queue.orders_outbox.id
  role_definition_name             = "Azure Service Bus Data Sender"
  principal_id                     = azurerm_user_assigned_identity.service["orders"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "orders_metrics_publisher" {
  scope                            = azurerm_application_insights.this.id
  role_definition_name             = "Monitoring Metrics Publisher"
  principal_id                     = azurerm_user_assigned_identity.service["orders"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "invoices_blob_contributor" {
  scope                            = "${azurerm_storage_account.this.id}/blobServices/default/containers/${azurerm_storage_container.invoice_documents.name}"
  role_definition_name             = "Storage Blob Data Contributor"
  principal_id                     = azurerm_user_assigned_identity.service["invoices"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "invoices_metrics_publisher" {
  scope                            = azurerm_application_insights.this.id
  role_definition_name             = "Monitoring Metrics Publisher"
  principal_id                     = azurerm_user_assigned_identity.service["invoices"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "audit_servicebus_receiver" {
  scope                            = azurerm_servicebus_subscription.order_audit.id
  role_definition_name             = "Azure Service Bus Data Receiver"
  principal_id                     = azurerm_user_assigned_identity.service["audit"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "audit_blob_contributor" {
  scope                            = "${azurerm_storage_account.this.id}/blobServices/default/containers/${azurerm_storage_container.audit_archive.name}"
  role_definition_name             = "Storage Blob Data Contributor"
  principal_id                     = azurerm_user_assigned_identity.service["audit"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "audit_metrics_publisher" {
  scope                            = azurerm_application_insights.this.id
  role_definition_name             = "Monitoring Metrics Publisher"
  principal_id                     = azurerm_user_assigned_identity.service["audit"].principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}

resource "azurerm_role_assignment" "deployment_resource_group_reader" {
  scope                            = azurerm_resource_group.this.id
  role_definition_name             = "Reader"
  principal_id                     = azurerm_user_assigned_identity.deployment.principal_id
  principal_type                   = "ServicePrincipal"
  skip_service_principal_aad_check = true
}
