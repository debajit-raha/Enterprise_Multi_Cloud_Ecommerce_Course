mock_provider "google" {}

variables {
  project_id          = "example-gcp-portability-lab"
  project_number      = "000000000000"
  billing_account_id  = "000000-000000-000000"
  region              = "us-central1"
  name_suffix         = "t6k2m9"
  expiry              = "2026-12-31"
  sql_admin_iam_email = "platform-admin@example.com"
  github_repository   = "example-org/ecommerce-platform"
  github_environment  = "gcp-dev"
  alarm_email         = "platform-alerts@example.com"
}

run "default_plan_is_private_iam_only_and_budget_guarded" {
  command = plan

  assert {
    condition     = output.environment == "gcp-dev" && output.region == "us-central1"
    error_message = "Default plan must use the allowlisted gcp-dev environment and approved region."
  }
  assert {
    condition     = output.vpc_cidr == "10.54.0.0/16" && output.vpc_name == "vpc-gcp-gcp-dev-t6k2m9"
    error_message = "GCP lab VPC must use the isolated 10.54.0.0/16 address space and isolated prefix."
  }
  assert {
    condition = (
      output.subnet_prefixes["private_services"] == "10.54.0.0/24" &&
      output.subnet_prefixes["services"] == "10.54.1.0/24"
    )
    error_message = "Private service access range and services subnet must be carved from the isolated VPC."
  }
  assert {
    condition     = output.private_networking_only == true
    error_message = "Cloud SQL must be private-only with no public IPv4 address."
  }
  assert {
    condition     = output.cloud_sql_public_ip_enabled == false && output.cloud_sql_private_network_enabled == true
    error_message = "Cloud SQL must disable public IPv4 and use the isolated VPC network."
  }
  assert {
    condition     = output.cloudsql_iam_auth_enabled == true
    error_message = "Cloud SQL IAM database authentication flag must be enabled."
  }
  assert {
    condition     = output.database_names == ["catalog", "orders"]
    error_message = "Default plan must create catalog and orders databases for the portability slice."
  }
  assert {
    condition     = output.sql_instance_name == "sql-gcp-gcp-dev-t6k2m9"
    error_message = "Cloud SQL instance name must use the isolated gcp-dev prefix."
  }
  assert {
    condition = (
      output.storage_public_access_prevention == "enforced" &&
      output.storage_uniform_bucket_level_access == true &&
      output.storage_versioning_enabled == true
    )
    error_message = "GCS buckets must enforce public access prevention, uniform access and versioning."
  }
  assert {
    condition     = output.storage_bucket_names == ["gcp-gcp-dev-t6k2m9-invoice-documents", "gcp-gcp-dev-t6k2m9-audit-archive"]
    error_message = "GCS bucket names must map to invoice documents and audit archive using the isolated prefix."
  }
  assert {
    condition = (
      output.pubsub_topic_names == [
        "orders-outbox",
        "notifications-dispatch",
        "ecommerce-events",
        "orders-outbox-dlq",
        "notifications-dispatch-dlq",
        "ecommerce-events-dlq",
      ] &&
      output.pubsub_subscription_names == [
        "orders-outbox-worker",
        "notifications-dispatch-worker",
        "catalog-projection",
        "order-audit",
      ]
    )
    error_message = "Pub/Sub topics and subscriptions must match the portability contract."
  }
  assert {
    condition = (
      output.pubsub_dead_letter_enabled == true &&
      output.pubsub_ack_deadline_seconds == 30 &&
      output.pubsub_max_delivery_attempts == 5
    )
    error_message = "Pub/Sub subscriptions must use bounded ack deadlines and dead-letter policies."
  }
  assert {
    condition     = output.service_account_count == 5 && output.role_assignment_count == 15 && output.wif_binding_count == 1
    error_message = "Four service accounts plus one deployment identity and scoped workload/deployment IAM bindings are required."
  }
  assert {
    condition     = output.metric_alert_count == 3 && output.monthly_budget_usd == 25
    error_message = "Three candidate metric alerts and a bounded monthly budget must be planned."
  }
  assert {
    condition = (
      output.common_labels["env"] == "gcp-dev" &&
      output.common_labels["iac-owner"] == "terraform-gcp" &&
      output.common_labels["data-class"] == "synthetic" &&
      output.common_labels["cost-center"] == "ecom-course"
    )
    error_message = "All label-supporting lab resources must carry the required isolation and cost labels."
  }
}

run "approved_sizing_override_stays_bounded" {
  command = plan
  variables {
    region                = "europe-west1"
    sql_tier              = "db-g1-small"
    sql_database_version  = "POSTGRES_17"
    sql_disk_size_gb      = 20
    database_names        = ["catalog", "orders", "inventory", "billing"]
    blob_retention_days   = 60
    ack_deadline_seconds  = 60
    max_delivery_attempts = 10
    monthly_budget_usd    = 50
  }

  assert {
    condition = (
      output.region == "europe-west1" &&
      output.database_names == ["catalog", "orders", "inventory", "billing"] &&
      output.pubsub_ack_deadline_seconds == 60 &&
      output.pubsub_max_delivery_attempts == 10
    )
    error_message = "Allowlisted overrides within documented bounds must plan cleanly."
  }
  assert {
    condition     = output.monthly_budget_usd == 50 && output.private_networking_only == true
    error_message = "Overrides must preserve the hard budget and private network guardrails."
  }
}

run "reject_non_gcp_dev_environment" {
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

run "reject_unapproved_region" {
  command = plan
  variables {
    region = "moon-base-1"
  }
  expect_failures = [var.region]
}

run "reject_budget_above_hard_cap" {
  command = plan
  variables {
    monthly_budget_usd = 1000
  }
  expect_failures = [var.monthly_budget_usd]
}

run "reject_unapproved_sql_tier" {
  command = plan
  variables {
    sql_tier = "db-custom-64-262144"
  }
  expect_failures = [var.sql_tier]
}

run "reject_overlapping_or_public_vpc_cidr" {
  command = plan
  variables {
    vpc_cidr = "10.53.0.0/16"
  }
  expect_failures = [var.vpc_cidr]
}

run "reject_duplicate_or_invalid_database_names" {
  command = plan
  variables {
    database_names = ["catalog", "catalog"]
  }
  expect_failures = [var.database_names]
}

run "reject_broad_github_repository" {
  command = plan
  variables {
    github_repository = "https://github.com/example-org/ecommerce-platform"
  }
  expect_failures = [var.github_repository]
}

run "reject_invalid_expiry_format" {
  command = plan
  variables {
    expiry = "persistent"
  }
  expect_failures = [var.expiry]
}

run "reject_malformed_admin_email" {
  command = plan
  variables {
    sql_admin_iam_email = "not-an-email"
  }
  expect_failures = [var.sql_admin_iam_email]
}

run "reject_malformed_billing_account" {
  command = plan
  variables {
    billing_account_id = "not-a-billing-account"
  }
  expect_failures = [var.billing_account_id]
}
