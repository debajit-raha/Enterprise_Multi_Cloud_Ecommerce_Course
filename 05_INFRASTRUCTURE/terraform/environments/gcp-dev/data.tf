resource "google_storage_bucket" "invoice_documents" {
  name                        = "${local.name_prefix}-invoice-documents"
  project                     = var.project_id
  location                    = var.region
  storage_class               = "STANDARD"
  uniform_bucket_level_access = local.guardrails.storage_uniform_bucket_level_access
  public_access_prevention    = local.guardrails.storage_public_access_prevention
  force_destroy               = false
  labels                      = local.common_labels

  versioning {
    enabled = local.guardrails.storage_versioning_enabled
  }

  soft_delete_policy {
    retention_duration_seconds = 604800
  }

  lifecycle_rule {
    condition {
      age        = var.blob_retention_days
      with_state = "ANY"
    }

    action {
      type = "Delete"
    }
  }

  depends_on = [google_project_service.required]
}

resource "google_storage_bucket" "audit_archive" {
  name                        = "${local.name_prefix}-audit-archive"
  project                     = var.project_id
  location                    = var.region
  storage_class               = "STANDARD"
  uniform_bucket_level_access = local.guardrails.storage_uniform_bucket_level_access
  public_access_prevention    = local.guardrails.storage_public_access_prevention
  force_destroy               = false
  labels                      = local.common_labels

  versioning {
    enabled = local.guardrails.storage_versioning_enabled
  }

  soft_delete_policy {
    retention_duration_seconds = 604800
  }

  lifecycle_rule {
    condition {
      age        = var.blob_retention_days
      with_state = "ANY"
    }

    action {
      type = "Delete"
    }
  }

  depends_on = [google_project_service.required]
}

resource "google_sql_database_instance" "this" {
  name                = "sql-${local.name_prefix}"
  project             = var.project_id
  region              = var.region
  database_version    = var.sql_database_version
  deletion_protection = false

  settings {
    tier                        = var.sql_tier
    edition                     = "ENTERPRISE"
    disk_size                   = var.sql_disk_size_gb
    disk_type                   = "PD_SSD"
    disk_autoresize             = false
    availability_type           = "ZONAL"
    deletion_protection_enabled = false
    user_labels                 = local.common_labels

    database_flags {
      name  = "cloudsql_iam_authentication"
      value = "on"
    }

    ip_configuration {
      ipv4_enabled                                  = local.guardrails.cloud_sql_public_ip_enabled
      private_network                               = google_compute_network.this.id
      ssl_mode                                      = "ENCRYPTED_ONLY"
      enable_private_path_for_google_cloud_services = true
    }

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = false
      start_time                     = "03:00"

      backup_retention_settings {
        retained_backups = 7
        retention_unit   = "COUNT"
      }
    }

    location_preference {
      zone = "${var.region}-a"
    }

    insights_config {
      query_insights_enabled = false
    }
  }

  depends_on = [
    google_project_service.required,
    google_service_networking_connection.private_vpc_connection,
  ]
}

resource "google_sql_user" "sql_admin" {
  project  = var.project_id
  instance = google_sql_database_instance.this.name
  name     = var.sql_admin_iam_email
  type     = "CLOUD_IAM_USER"
}

resource "google_sql_database" "service" {
  for_each = toset(var.database_names)

  project  = var.project_id
  instance = google_sql_database_instance.this.name
  name     = each.value
  charset  = "UTF8"
}
