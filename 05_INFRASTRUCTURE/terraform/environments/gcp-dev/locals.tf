locals {
  name_prefix  = "gcp-${var.environment}-${var.name_suffix}"
  app_services = toset(["catalog", "orders", "invoices", "audit"])

  required_services = toset([
    "cloudbilling.googleapis.com",
    "cloudresourcemanager.googleapis.com",
    "compute.googleapis.com",
    "iam.googleapis.com",
    "iamcredentials.googleapis.com",
    "logging.googleapis.com",
    "monitoring.googleapis.com",
    "pubsub.googleapis.com",
    "serviceusage.googleapis.com",
    "servicenetworking.googleapis.com",
    "sqladmin.googleapis.com",
    "storage.googleapis.com",
    "billingbudgets.googleapis.com",
  ])

  common_labels = {
    env         = var.environment
    owner       = var.owner
    purpose     = "${var.project}-gcp-portability-lab"
    expiry      = var.expiry
    iac-owner   = "terraform-gcp"
    data-class  = var.data_class
    cost-center = var.cost_center
    track       = "gcp-portability-disposable"
  }

  subnet_prefixes = {
    private_services = cidrsubnet(var.vpc_cidr, 8, 0)
    services         = cidrsubnet(var.vpc_cidr, 8, 1)
  }

  wif_audience = "https://iam.googleapis.com/projects/${var.project_number}/locations/global/workloadIdentityPools/wif-${local.name_prefix}/providers/github"

  guardrails = {
    required_service_count              = length(local.required_services)
    cloud_sql_public_ip_enabled         = false
    cloud_sql_private_network_enabled   = true
    cloudsql_iam_auth_enabled           = true
    storage_public_access_prevention    = "enforced"
    storage_uniform_bucket_level_access = true
    storage_versioning_enabled          = true
    pubsub_dead_letter_enabled          = true
    pubsub_message_retention            = "604800s"
    pubsub_ack_deadline_seconds         = var.ack_deadline_seconds
    pubsub_max_delivery_attempts        = var.max_delivery_attempts
    metric_alert_count                  = 3
    service_account_count               = length(local.app_services) + 1
    role_assignment_count               = 15
    wif_binding_count                   = 1
    database_names                      = [for name in var.database_names : name]
  }
}
