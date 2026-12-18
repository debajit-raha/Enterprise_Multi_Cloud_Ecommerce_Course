resource "azurerm_servicebus_namespace" "this" {
  name                          = "sb-${local.name_prefix}"
  resource_group_name           = azurerm_resource_group.this.name
  location                      = azurerm_resource_group.this.location
  sku                           = local.guardrails.servicebus_sku
  capacity                      = 1
  minimum_tls_version           = "1.2"
  local_auth_enabled            = local.guardrails.servicebus_local_auth_enabled
  public_network_access_enabled = local.guardrails.servicebus_public_network_access
  tags                          = local.common_tags
}

resource "azurerm_servicebus_queue" "orders_outbox" {
  name                                    = "orders-outbox"
  namespace_id                            = azurerm_servicebus_namespace.this.id
  lock_duration                           = local.guardrails.servicebus_lock_duration
  max_delivery_count                      = local.guardrails.servicebus_max_delivery_count
  dead_lettering_on_message_expiration    = true
  requires_duplicate_detection            = true
  duplicate_detection_history_time_window = "PT10M"
  default_message_ttl                     = "P7D"
  status                                  = "Active"
}

resource "azurerm_servicebus_queue" "notifications_dispatch" {
  name                                    = "notifications-dispatch"
  namespace_id                            = azurerm_servicebus_namespace.this.id
  lock_duration                           = local.guardrails.servicebus_lock_duration
  max_delivery_count                      = local.guardrails.servicebus_max_delivery_count
  dead_lettering_on_message_expiration    = true
  requires_duplicate_detection            = true
  duplicate_detection_history_time_window = "PT10M"
  default_message_ttl                     = "P7D"
  status                                  = "Active"
}

resource "azurerm_servicebus_topic" "ecommerce_events" {
  name                                    = "ecommerce-events"
  namespace_id                            = azurerm_servicebus_namespace.this.id
  support_ordering                        = false
  requires_duplicate_detection            = true
  duplicate_detection_history_time_window = "PT10M"
  default_message_ttl                     = "P7D"
  status                                  = "Active"
}

resource "azurerm_servicebus_subscription" "catalog_projection" {
  name                                      = "catalog-projection"
  topic_id                                  = azurerm_servicebus_topic.ecommerce_events.id
  max_delivery_count                        = local.guardrails.servicebus_max_delivery_count
  lock_duration                             = local.guardrails.servicebus_lock_duration
  dead_lettering_on_message_expiration      = true
  dead_lettering_on_filter_evaluation_error = true
  default_message_ttl                       = "P7D"
  status                                    = "Active"
}

resource "azurerm_servicebus_subscription" "order_audit" {
  name                                      = "order-audit"
  topic_id                                  = azurerm_servicebus_topic.ecommerce_events.id
  max_delivery_count                        = local.guardrails.servicebus_max_delivery_count
  lock_duration                             = local.guardrails.servicebus_lock_duration
  dead_lettering_on_message_expiration      = true
  dead_lettering_on_filter_evaluation_error = true
  default_message_ttl                       = "P7D"
  status                                    = "Active"
}
