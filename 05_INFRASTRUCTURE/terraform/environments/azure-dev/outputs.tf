output "environment" {
  description = "Explicit allowlisted disposable environment."
  value       = var.environment
}

output "resource_group_name" {
  description = "Resource group owning the isolated Azure portability lab."
  value       = azurerm_resource_group.this.name
}

output "location" {
  description = "Approved Azure region."
  value       = azurerm_resource_group.this.location
}

output "name_prefix" {
  description = "Naming prefix proving isolation from tf-aws-dev and cdk-aws-cdk-lab."
  value       = local.name_prefix
}

output "vnet_cidr" {
  description = "Isolated private address space."
  value       = var.vnet_cidr
}

output "subnet_prefixes" {
  description = "Private subnet prefixes derived from vnet_cidr."
  value       = local.subnet_prefixes
}

output "private_networking_only" {
  description = "True when PostgreSQL, Blob and Service Bus are private-only."
  value = (
    !local.guardrails.postgres_public_network_access_enabled &&
    local.guardrails.storage_public_network_access == "Disabled" &&
    !local.guardrails.servicebus_public_network_access
  )
}

output "private_endpoint_count" {
  description = "Number of private endpoints planned (Blob and Service Bus)."
  value       = local.guardrails.private_endpoint_count
}

output "private_dns_zone_count" {
  description = "Number of private DNS zones linked to the VNet."
  value       = local.guardrails.private_dns_zone_count
}

output "postgres_fqdn" {
  description = "Private PostgreSQL Flexible Server FQDN."
  value       = azurerm_postgresql_flexible_server.this.fqdn
}

output "postgres_public_network_access_enabled" {
  description = "Must be false; PostgreSQL is VNet-injected only."
  value       = local.guardrails.postgres_public_network_access_enabled
}

output "postgres_entra_auth_enabled" {
  description = "True when Microsoft Entra authentication is enabled."
  value       = local.guardrails.postgres_entra_auth_enabled
}

output "postgres_password_auth_enabled" {
  description = "Must be false; no static database password is configured."
  value       = local.guardrails.postgres_password_auth_enabled
}

output "database_names" {
  description = "Service databases planned for the catalogue + order slice."
  value       = local.guardrails.database_names
}

output "storage_account_name" {
  description = "Globally unique storage account name for this lab suffix."
  value       = azurerm_storage_account.this.name
}

output "storage_public_network_access" {
  description = "Storage account public network access setting."
  value       = local.guardrails.storage_public_network_access
}

output "storage_shared_access_key_enabled" {
  description = "Must be false; Blob access uses Entra managed identity only."
  value       = local.guardrails.storage_shared_access_key_enabled
}

output "storage_https_only" {
  description = "HTTPS-only storage transport."
  value       = local.guardrails.storage_https_only
}

output "storage_min_tls_version" {
  description = "Minimum storage TLS version."
  value       = local.guardrails.storage_min_tls_version
}

output "storage_blob_retention_days" {
  description = "Lifecycle deletion window for disposable objects/versions/snapshots."
  value       = local.guardrails.blob_retention_days
}

output "blob_container_names" {
  description = "Private Blob containers mapped to invoice and audit storage."
  value       = [azurerm_storage_container.invoice_documents.name, azurerm_storage_container.audit_archive.name]
}

output "servicebus_namespace_name" {
  description = "Premium Service Bus namespace with private endpoint and TLS 1.2."
  value       = azurerm_servicebus_namespace.this.name
}

output "servicebus_sku" {
  description = "Service Bus tier; Premium is required for private networking."
  value       = local.guardrails.servicebus_sku
}

output "servicebus_public_network_access_enabled" {
  description = "Must be false; Service Bus is reachable only through the private endpoint."
  value       = local.guardrails.servicebus_public_network_access
}

output "servicebus_local_auth_enabled" {
  description = "Must be false; SAS local auth is disabled in favor of Entra managed identity."
  value       = local.guardrails.servicebus_local_auth_enabled
}

output "servicebus_lock_duration" {
  description = "Peek-lock duration for Service Bus queues and subscriptions."
  value       = local.guardrails.servicebus_lock_duration
}

output "servicebus_max_delivery_count" {
  description = "Maximum delivery attempts before dead-lettering."
  value       = local.guardrails.servicebus_max_delivery_count
}

output "servicebus_queue_names" {
  description = "Queues planned for the small portability slice."
  value       = [azurerm_servicebus_queue.orders_outbox.name, azurerm_servicebus_queue.notifications_dispatch.name]
}

output "servicebus_topic_name" {
  description = "Topic used for the event fan-out contract reference."
  value       = azurerm_servicebus_topic.ecommerce_events.name
}

output "servicebus_subscription_names" {
  description = "Subscriptions on the portability event topic."
  value       = [azurerm_servicebus_subscription.catalog_projection.name, azurerm_servicebus_subscription.order_audit.name]
}

output "managed_identity_count" {
  description = "Four application identities plus one GitHub OIDC deployment identity."
  value       = local.guardrails.managed_identity_count
}

output "managed_identity_client_ids" {
  description = "Client IDs for managed identities (no client secrets exist)."
  value = merge(
    { for service, identity in azurerm_user_assigned_identity.service : service => identity.client_id },
    { deployment = azurerm_user_assigned_identity.deployment.client_id }
  )
}

output "role_assignment_count" {
  description = "Scoped built-in role assignments for service and deployment identities."
  value       = local.guardrails.role_assignment_count
}

output "log_analytics_workspace_id" {
  description = "Log Analytics workspace receiving diagnostics and App Insights telemetry."
  value       = azurerm_log_analytics_workspace.this.id
}

output "application_insights_connection_string" {
  description = "App Insights connection string (sensitive; use managed identity/RBAC at runtime)."
  value       = azurerm_application_insights.this.connection_string
  sensitive   = true
}

output "metric_alert_count" {
  description = "Number of Azure Monitor metric alerts."
  value       = local.guardrails.metric_alert_count
}

output "monthly_budget_usd" {
  description = "Hard monthly budget guardrail amount in USD."
  value       = var.monthly_budget_usd
}

output "budget_start_date" {
  description = "First day of the approved budget month."
  value       = var.budget_start_date
}

output "common_tags" {
  description = "Required tags applied to taggable lab resources."
  value       = local.common_tags
}
