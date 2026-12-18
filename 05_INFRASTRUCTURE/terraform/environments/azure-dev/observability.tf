resource "azurerm_log_analytics_workspace" "this" {
  name                         = "law-${local.name_prefix}"
  location                     = azurerm_resource_group.this.location
  resource_group_name          = azurerm_resource_group.this.name
  sku                          = "PerGB2018"
  retention_in_days            = var.log_retention_days
  daily_quota_gb               = var.log_daily_quota_gb
  local_authentication_enabled = false
  tags                         = local.common_tags
}

resource "azurerm_application_insights" "this" {
  name                                 = "appi-${local.name_prefix}"
  location                             = azurerm_resource_group.this.location
  resource_group_name                  = azurerm_resource_group.this.name
  application_type                     = "web"
  workspace_id                         = azurerm_log_analytics_workspace.this.id
  retention_in_days                    = var.log_retention_days
  daily_data_cap_in_gb                 = var.app_insights_daily_data_cap_gb
  daily_data_cap_notifications_enabled = true
  sampling_percentage                  = 100
  local_authentication_enabled         = false
  internet_ingestion_enabled           = local.guardrails.monitoring_public_ingestion_enabled
  internet_query_enabled               = local.guardrails.monitoring_public_ingestion_enabled
  ip_masking_enabled                   = true
  tags                                 = local.common_tags
}

resource "azurerm_monitor_action_group" "this" {
  name                = "ag-${local.name_prefix}"
  resource_group_name = azurerm_resource_group.this.name
  short_name          = "azptalerts"
  tags                = local.common_tags

  email_receiver {
    name                    = "primary-email"
    email_address           = var.alarm_email
    use_common_alert_schema = true
  }
}

resource "azurerm_monitor_metric_alert" "postgres_cpu_high" {
  name                = "alert-${local.name_prefix}-postgres-cpu"
  resource_group_name = azurerm_resource_group.this.name
  scopes              = [azurerm_postgresql_flexible_server.this.id]
  description         = "PostgreSQL Flexible Server average CPU is above 80 percent."
  enabled             = true
  auto_mitigate       = true
  frequency           = "PT1M"
  window_size         = "PT5M"
  severity            = 2
  tags                = local.common_tags

  criteria {
    metric_namespace = "Microsoft.DBforPostgreSQL/flexibleServers"
    metric_name      = "cpu_percent"
    aggregation      = "Average"
    operator         = "GreaterThan"
    threshold        = 80
  }

  action {
    action_group_id = azurerm_monitor_action_group.this.id
  }
}

resource "azurerm_monitor_metric_alert" "servicebus_dead_letters" {
  name                = "alert-${local.name_prefix}-servicebus-dlq"
  resource_group_name = azurerm_resource_group.this.name
  scopes              = [azurerm_servicebus_namespace.this.id]
  description         = "Service Bus dead-lettered message count is one or more."
  enabled             = true
  auto_mitigate       = true
  frequency           = "PT1M"
  window_size         = "PT5M"
  severity            = 2
  tags                = local.common_tags

  criteria {
    metric_namespace = "Microsoft.ServiceBus/namespaces"
    metric_name      = "DeadletteredMessages"
    aggregation      = "Maximum"
    operator         = "GreaterThan"
    threshold        = 0
  }

  action {
    action_group_id = azurerm_monitor_action_group.this.id
  }
}

resource "azurerm_monitor_metric_alert" "storage_availability_low" {
  name                = "alert-${local.name_prefix}-storage-availability"
  resource_group_name = azurerm_resource_group.this.name
  scopes              = [azurerm_storage_account.this.id]
  description         = "Storage account average availability is below 99.9 percent."
  enabled             = true
  auto_mitigate       = true
  frequency           = "PT1M"
  window_size         = "PT5M"
  severity            = 1
  tags                = local.common_tags

  criteria {
    metric_namespace = "Microsoft.Storage/storageAccounts"
    metric_name      = "Availability"
    aggregation      = "Average"
    operator         = "LessThan"
    threshold        = 99.9
  }

  action {
    action_group_id = azurerm_monitor_action_group.this.id
  }
}

resource "azurerm_monitor_diagnostic_setting" "postgres_logs" {
  name                       = "diag-${local.name_prefix}-postgres"
  target_resource_id         = azurerm_postgresql_flexible_server.this.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.this.id

  enabled_log {
    category = "PostgreSQLLogs"
  }

  enabled_metric {
    category = "AllMetrics"
  }
}

resource "azurerm_consumption_budget_resource_group" "this" {
  name              = "budget-${local.name_prefix}-monthly"
  resource_group_id = azurerm_resource_group.this.id
  amount            = var.monthly_budget_usd
  time_grain        = "Monthly"

  time_period {
    start_date = var.budget_start_date
  }

  notification {
    enabled        = true
    threshold      = 50
    operator       = "GreaterThanOrEqualTo"
    contact_emails = [var.alarm_email]
  }

  notification {
    enabled        = true
    threshold      = 80
    operator       = "GreaterThanOrEqualTo"
    contact_emails = [var.alarm_email]
  }

  notification {
    enabled        = true
    threshold      = 100
    operator       = "GreaterThanOrEqualTo"
    contact_emails = [var.alarm_email]
  }
}
