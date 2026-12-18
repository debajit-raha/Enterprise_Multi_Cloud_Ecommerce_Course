resource "google_service_account" "service" {
  for_each = local.app_services

  project      = var.project_id
  account_id   = "sa-${local.name_prefix}-${each.key}"
  display_name = "GCP portability ${each.key} service identity"
  description  = "Disposable least-privilege service identity for the ${each.key} portability contract; no static key is created."

  depends_on = [google_project_service.required]
}

resource "google_service_account" "deployment" {
  project      = var.project_id
  account_id   = "sa-${local.name_prefix}-deploy"
  display_name = "GCP portability deployment identity"
  description  = "Deployment identity intended for GitHub OIDC workload identity federation; no static key is created."

  depends_on = [google_project_service.required]
}

resource "google_iam_workload_identity_pool" "github" {
  project                   = var.project_id
  workload_identity_pool_id = "wif-${local.name_prefix}"
  display_name              = "GitHub Actions OIDC pool for ${var.environment}"
  description               = "Isolated workload identity pool for restricted GitHub OIDC federation; no AWS/Azure pool reuse."

  depends_on = [google_project_service.required]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  project                            = var.project_id
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github"
  display_name                       = "GitHub Actions OIDC provider"
  description                        = "OIDC provider restricted by repository and environment attribute condition."

  attribute_mapping = {
    "google.subject"        = "assertion.sub"
    "attribute.repository"  = "assertion.repository"
    "attribute.environment" = "assertion.environment"
  }

  attribute_condition = "assertion.repository == \"${var.github_repository}\" && assertion.environment == \"${var.github_environment}\""

  oidc {
    issuer_uri        = "https://token.actions.githubusercontent.com"
    allowed_audiences = [local.wif_audience]
  }
}

resource "google_service_account_iam_member" "github_wif_user" {
  service_account_id = google_service_account.deployment.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/projects/${var.project_number}/locations/global/workloadIdentityPools/${google_iam_workload_identity_pool.github.workload_identity_pool_id}/attribute.repository/${var.github_repository}"
}

resource "google_project_iam_member" "service_metric_writer" {
  for_each = local.app_services

  project = var.project_id
  role    = "roles/monitoring.metricWriter"
  member  = "serviceAccount:${google_service_account.service[each.key].email}"
}

resource "google_project_iam_member" "service_log_writer" {
  for_each = local.app_services

  project = var.project_id
  role    = "roles/logging.logWriter"
  member  = "serviceAccount:${google_service_account.service[each.key].email}"
}

resource "google_project_iam_member" "service_cloudsql_client" {
  for_each = toset(["catalog", "orders"])

  project = var.project_id
  role    = "roles/cloudsql.client"
  member  = "serviceAccount:${google_service_account.service[each.key].email}"
}

resource "google_project_iam_member" "deployment_viewer" {
  project = var.project_id
  role    = "roles/viewer"
  member  = "serviceAccount:${google_service_account.deployment.email}"
}

resource "google_pubsub_topic_iam_member" "orders_publisher" {
  project = var.project_id
  topic   = google_pubsub_topic.orders_outbox.name
  role    = "roles/pubsub.publisher"
  member  = "serviceAccount:${google_service_account.service["orders"].email}"
}

resource "google_pubsub_subscription_iam_member" "audit_subscriber" {
  project      = var.project_id
  subscription = google_pubsub_subscription.order_audit.name
  role         = "roles/pubsub.subscriber"
  member       = "serviceAccount:${google_service_account.service["audit"].email}"
}

resource "google_storage_bucket_iam_member" "invoices_object_admin" {
  bucket = google_storage_bucket.invoice_documents.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.service["invoices"].email}"
}

resource "google_storage_bucket_iam_member" "audit_object_admin" {
  bucket = google_storage_bucket.audit_archive.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.service["audit"].email}"
}
