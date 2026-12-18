output "environment" {
  description = "Explicit allowlisted disposable environment."
  value       = var.environment
}

output "project_id" {
  description = "Approved Google Cloud project ID."
  value       = var.project_id
}

output "project_number" {
  description = "Approved numeric project number used for workload identity principal sets."
  value       = var.project_number
}

output "region" {
  description = "Approved GCP region allowlist value."
  value       = var.region
}

output "name_prefix" {
  description = "Naming prefix proving isolation from AWS/Azure/CDK tracks."
  value       = local.name_prefix
}

output "vpc_cidr" {
  description = "Isolated private address space."
  value       = var.vpc_cidr
}

output "vpc_name" {
  description = "Isolated VPC name."
  value       = google_compute_network.this.name
}

output "subnet_prefixes" {
  description = "Private subnet and private service access ranges derived from vpc_cidr."
  value       = local.subnet_prefixes
}

output "private_networking_only" {
  description = "True when Cloud SQL public IP is disabled and private network plus private services range are configured."
  value = (
    !local.guardrails.cloud_sql_public_ip_enabled &&
    local.guardrails.cloud_sql_private_network_enabled
  )
}

output "cloud_sql_public_ip_enabled" {
  description = "Must be false; Cloud SQL has no public IPv4 address."
  value       = local.guardrails.cloud_sql_public_ip_enabled
}

output "cloud_sql_private_network_enabled" {
  description = "True when Cloud SQL is configured for the isolated private VPC network."
  value       = local.guardrails.cloud_sql_private_network_enabled
}

output "cloudsql_iam_auth_enabled" {
  description = "True when Cloud SQL IAM database authentication flag is configured."
  value       = local.guardrails.cloudsql_iam_auth_enabled
}

output "sql_instance_name" {
  description = "Cloud SQL instance name (private IP, Enterprise edition, single-zone lab)."
  value       = google_sql_database_instance.this.name
}

output "database_names" {
  description = "Service databases planned for the catalogue + order slice."
  value       = local.guardrails.database_names
}

output "storage_bucket_names" {
  description = "Private uniform-access buckets mapped to invoice documents and audit archive."
  value       = [google_storage_bucket.invoice_documents.name, google_storage_bucket.audit_archive.name]
}

output "storage_public_access_prevention" {
  description = "GCS public access prevention setting."
  value       = local.guardrails.storage_public_access_prevention
}

output "storage_uniform_bucket_level_access" {
  description = "True when uniform bucket-level access is enabled."
  value       = local.guardrails.storage_uniform_bucket_level_access
}

output "storage_versioning_enabled" {
  description = "True when GCS object versioning is enabled."
  value       = local.guardrails.storage_versioning_enabled
}

output "storage_blob_retention_days" {
  description = "Lifecycle deletion age for disposable GCS objects and noncurrent versions."
  value       = var.blob_retention_days
}

output "pubsub_topic_names" {
  description = "Pub/Sub topics covering queues, event fan-out and dead-letter routes."
  value = [
    google_pubsub_topic.orders_outbox.name,
    google_pubsub_topic.notifications_dispatch.name,
    google_pubsub_topic.ecommerce_events.name,
    google_pubsub_topic.orders_outbox_dlq.name,
    google_pubsub_topic.notifications_dispatch_dlq.name,
    google_pubsub_topic.ecommerce_events_dlq.name,
  ]
}

output "pubsub_subscription_names" {
  description = "Pub/Sub subscriptions covering worker queues and event fan-out consumers."
  value = [
    google_pubsub_subscription.orders_outbox_worker.name,
    google_pubsub_subscription.notifications_dispatch_worker.name,
    google_pubsub_subscription.catalog_projection.name,
    google_pubsub_subscription.order_audit.name,
  ]
}

output "pubsub_dead_letter_enabled" {
  description = "True when all Pub/Sub subscriptions configure a dead-letter policy."
  value       = local.guardrails.pubsub_dead_letter_enabled
}

output "pubsub_ack_deadline_seconds" {
  description = "Bounded acknowledgement deadline for Pub/Sub subscriptions."
  value       = local.guardrails.pubsub_ack_deadline_seconds
}

output "pubsub_max_delivery_attempts" {
  description = "Bounded maximum delivery attempts before dead-lettering."
  value       = local.guardrails.pubsub_max_delivery_attempts
}

output "service_account_count" {
  description = "Four service accounts plus one deployment service account."
  value       = local.guardrails.service_account_count
}

output "role_assignment_count" {
  description = "Scoped workload and deployment IAM bindings (excluding the WIF principal binding)."
  value       = local.guardrails.role_assignment_count
}

output "wif_binding_count" {
  description = "Workload Identity Federation principal binding count for the deployment identity."
  value       = local.guardrails.wif_binding_count
}

output "metric_alert_count" {
  description = "Number of candidate Cloud Monitoring alert policies."
  value       = local.guardrails.metric_alert_count
}

output "monthly_budget_usd" {
  description = "Hard monthly budget guardrail amount in USD."
  value       = var.monthly_budget_usd
}

output "common_labels" {
  description = "Required labels applied to label-supporting lab resources."
  value       = local.common_labels
}
