mock_provider "azurerm" {}

variables {
  subscription_id               = "00000000-0000-0000-0000-000000000001"
  tenant_id                     = "00000000-0000-0000-0000-000000000002"
  location                      = "eastus"
  name_suffix                   = "t6k2m9"
  expiry                        = "2026-12-31"
  postgres_admin_object_id      = "00000000-0000-0000-0000-000000000003"
  postgres_admin_principal_name = "platform-admin@contoso.example"
  github_oidc_subject           = "repo:example-org/ecommerce-platform:environment:azure-dev"
  alarm_email                   = "platform-alerts@contoso.example"
  budget_start_date             = "2026-12-01T00:00:00Z"
}

run "default_plan_is_private_entra_only_and_budget_guarded" {
  command = plan

  assert {
    condition     = output.environment == "azure-dev" && output.location == "eastus"
    error_message = "Default plan must use the allowlisted azure-dev environment and approved region."
  }
  assert {
    condition     = output.vnet_cidr == "10.53.0.0/16"
    error_message = "Azure lab VNet must use the isolated 10.53.0.0/16 address space."
  }
  assert {
    condition = (
      output.subnet_prefixes["postgres"] == "10.53.1.0/24" &&
      output.subnet_prefixes["private_endpoints"] == "10.53.2.0/24" &&
      output.subnet_prefixes["services"] == "10.53.3.0/24"
    )
    error_message = "Subnets must be carved from the isolated Azure VNet without overlap."
  }
  assert {
    condition     = output.private_networking_only == true
    error_message = "PostgreSQL, Blob Storage and Service Bus must be private-only by default."
  }
  assert {
    condition     = output.postgres_public_network_access_enabled == false
    error_message = "PostgreSQL Flexible Server must not enable public network access."
  }
  assert {
    condition     = output.postgres_entra_auth_enabled == true && output.postgres_password_auth_enabled == false
    error_message = "PostgreSQL must use Entra authentication with password authentication disabled."
  }
  assert {
    condition     = output.database_names == ["catalog", "orders"]
    error_message = "Default plan must create catalog and orders databases for the portability slice."
  }
  assert {
    condition = (
      output.storage_public_network_access == "Disabled" &&
      output.storage_shared_access_key_enabled == false &&
      output.storage_https_only == true &&
      output.storage_min_tls_version == "TLS1_2"
    )
    error_message = "Blob Storage must be private, Entra-authorized, HTTPS-only and TLS 1.2+."
  }
  assert {
    condition     = output.blob_container_names == ["invoice-documents", "audit-archive"]
    error_message = "Blob containers must stay private and map to invoice documents and audit archive."
  }
  assert {
    condition = (
      output.servicebus_sku == "Premium" &&
      output.servicebus_public_network_access_enabled == false &&
      output.servicebus_local_auth_enabled == false
    )
    error_message = "Service Bus must use Premium private networking, public access disabled and local auth disabled."
  }
  assert {
    condition = (
      output.servicebus_queue_names == ["orders-outbox", "notifications-dispatch"] &&
      output.servicebus_topic_name == "ecommerce-events" &&
      output.servicebus_subscription_names == ["catalog-projection", "order-audit"]
    )
    error_message = "Service Bus queues, topic and subscriptions must match the portability contract."
  }
  assert {
    condition     = output.servicebus_lock_duration == "PT30S" && output.servicebus_max_delivery_count == 5
    error_message = "Service Bus locks and delivery limits must remain bounded for the disposable lab."
  }
  assert {
    condition     = output.private_dns_zone_count == 3 && output.private_endpoint_count == 2
    error_message = "Three private DNS zones and two private endpoints must be planned."
  }
  assert {
    condition     = output.managed_identity_count == 5 && output.role_assignment_count == 9
    error_message = "Four service identities and one deployment identity with scoped role assignments are required."
  }
  assert {
    condition     = output.metric_alert_count == 3 && output.monthly_budget_usd == 25
    error_message = "Three metric alerts and a bounded monthly budget must be planned."
  }
  assert {
    condition = (
      output.common_tags["env"] == "azure-dev" &&
      output.common_tags["iac-owner"] == "terraform-azure" &&
      output.common_tags["data-class"] == "synthetic" &&
      output.common_tags["cost-center"] == "ecom-course"
    )
    error_message = "All taggable lab resources must carry the required isolation and cost tags."
  }
  assert {
    condition     = output.storage_account_name == "azptazuredevt6k2m9st"
    error_message = "Storage account naming must use the isolated prefix and suffix."
  }
}

run "approved_sizing_override_stays_bounded" {
  command = plan
  variables {
    location            = "westeurope"
    postgres_sku_name   = "B_Standard_B2s"
    postgres_version    = "17"
    postgres_storage_mb = 65536
    database_names      = ["catalog", "orders", "inventory", "billing"]
    log_retention_days  = 60
    monthly_budget_usd  = 50
  }

  assert {
    condition     = output.location == "westeurope" && output.database_names == ["catalog", "orders", "inventory", "billing"]
    error_message = "Allowlisted overrides within documented bounds must plan cleanly."
  }
  assert {
    condition     = output.monthly_budget_usd == 50 && output.private_networking_only == true
    error_message = "Overrides must preserve the hard budget and private network guardrails."
  }
}

run "reject_non_azure_dev_environment" {
  command = plan
  variables {
    environment = "production"
  }
  expect_failures = [var.environment]
}

run "reject_non_synthetic_data_class" {
  command = plan
  variables {
    data_class = "customer"
  }
  expect_failures = [var.data_class]
}

run "reject_unapproved_location" {
  command = plan
  variables {
    location = "moonbase"
  }
  expect_failures = [var.location]
}

run "reject_budget_above_hard_cap" {
  command = plan
  variables {
    monthly_budget_usd = 1000
  }
  expect_failures = [var.monthly_budget_usd]
}

run "reject_unapproved_postgres_sku" {
  command = plan
  variables {
    postgres_sku_name = "GP_Standard_D64s_v3"
  }
  expect_failures = [var.postgres_sku_name]
}

run "reject_public_or_non_isolated_vnet_cidr" {
  command = plan
  variables {
    vnet_cidr = "0.0.0.0/16"
  }
  expect_failures = [var.vnet_cidr]
}

run "reject_duplicate_or_invalid_database_names" {
  command = plan
  variables {
    database_names = ["catalog", "catalog"]
  }
  expect_failures = [var.database_names]
}

run "reject_broad_github_oidc_subject" {
  command = plan
  variables {
    github_oidc_subject = "repo:example-org/ecommerce-platform:branch:main"
  }
  expect_failures = [var.github_oidc_subject]
}

run "reject_invalid_expiry_format" {
  command = plan
  variables {
    expiry = "persistent"
  }
  expect_failures = [var.expiry]
}

run "reject_non_first_day_budget_timestamp" {
  command = plan
  variables {
    budget_start_date = "2026-12-02T00:00:00Z"
  }
  expect_failures = [var.budget_start_date]
}

run "reject_malformed_admin_object_id" {
  command = plan
  variables {
    postgres_admin_object_id = "not-a-guid"
  }
  expect_failures = [var.postgres_admin_object_id]
}
