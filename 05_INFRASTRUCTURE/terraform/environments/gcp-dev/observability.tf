resource "google_monitoring_notification_channel" "email" {
  project      = var.project_id
  display_name = "GCP portability alerts ${var.environment}"
  type         = "email"
  enabled      = true
  labels = {
    email_address = var.alarm_email
  }
  user_labels = local.common_labels

  depends_on = [google_project_service.required]
}

resource "google_monitoring_alert_policy" "cloudsql_cpu_high" {
  project               = var.project_id
  display_name          = "GCP portability Cloud SQL CPU high ${local.name_prefix}"
  combiner              = "OR"
  enabled               = true
  severity              = "ERROR"
  user_labels           = local.common_labels
  notification_channels = [google_monitoring_notification_channel.email.id]

  conditions {
    display_name = "Cloud SQL CPU utilization above 0.8"

    condition_threshold {
      filter          = "resource.type=\"cloudsql_database\" AND metric.type=\"cloudsql.googleapis.com/database/cpu/utilization\""
      comparison      = "COMPARISON_GT"
      threshold_value = 0.8
      duration        = "300s"

      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_MEAN"
      }

      trigger {
        count = 1
      }
    }
  }

  documentation {
    mime_type = "text/markdown"
    subject   = "GCP portability Cloud SQL CPU alert"
    content   = "Candidate Cloud SQL CPU alert for the disposable gcp-dev portability lab; metric availability must be verified in an approved project before apply."
  }

  depends_on = [google_project_service.required]
}

resource "google_monitoring_alert_policy" "pubsub_dead_letter_messages" {
  project               = var.project_id
  display_name          = "GCP portability Pub/Sub dead-letter messages ${local.name_prefix}"
  combiner              = "OR"
  enabled               = true
  severity              = "ERROR"
  user_labels           = local.common_labels
  notification_channels = [google_monitoring_notification_channel.email.id]

  conditions {
    display_name = "Pub/Sub subscription dead-letter messages greater than zero"

    condition_threshold {
      filter          = "resource.type=\"pubsub_subscription\" AND metric.type=\"pubsub.googleapis.com/subscription/dead_letter_message_count\""
      comparison      = "COMPARISON_GT"
      threshold_value = 0
      duration        = "300s"

      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_RATE"
      }

      trigger {
        count = 1
      }
    }
  }

  documentation {
    mime_type = "text/markdown"
    subject   = "GCP portability Pub/Sub dead-letter alert"
    content   = "Candidate Pub/Sub dead-letter alert. This is not a claim of Cloud Monitoring metric or alert parity with CloudWatch/SNS."
  }

  depends_on = [google_project_service.required]
}

resource "google_monitoring_alert_policy" "storage_request_errors" {
  project               = var.project_id
  display_name          = "GCP portability Storage request errors ${local.name_prefix}"
  combiner              = "OR"
  enabled               = true
  severity              = "ERROR"
  user_labels           = local.common_labels
  notification_channels = [google_monitoring_notification_channel.email.id]

  conditions {
    display_name = "Cloud Storage non-OK API request count greater than zero"

    condition_threshold {
      filter          = "resource.type=\"gcs_bucket\" AND metric.type=\"storage.googleapis.com/api/request_count\" AND metric.labels.response_code!=\"OK\""
      comparison      = "COMPARISON_GT"
      threshold_value = 0
      duration        = "300s"

      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_RATE"
      }

      trigger {
        count = 1
      }
    }
  }

  documentation {
    mime_type = "text/markdown"
    subject   = "GCP portability Cloud Storage error alert"
    content   = "Candidate Cloud Storage API error alert for the disposable gcp-dev lab; response-code label behavior and alert delivery must be verified before cloud apply."
  }

  depends_on = [google_project_service.required]
}

resource "google_billing_budget" "monthly" {
  billing_account = var.billing_account_id
  display_name    = "budget-${local.name_prefix}-monthly"

  budget_filter {
    projects        = ["projects/${var.project_number}"]
    calendar_period = "MONTH"
  }

  amount {
    specified_amount {
      currency_code = "USD"
      units         = tostring(var.monthly_budget_usd)
    }
  }

  threshold_rules {
    threshold_percent = 0.5
    spend_basis       = "CURRENT_SPEND"
  }

  threshold_rules {
    threshold_percent = 0.8
    spend_basis       = "CURRENT_SPEND"
  }

  threshold_rules {
    threshold_percent = 1.0
    spend_basis       = "CURRENT_SPEND"
  }

  all_updates_rule {
    monitoring_notification_channels = [google_monitoring_notification_channel.email.id]
    disable_default_iam_recipients   = true
  }

  depends_on = [google_project_service.required]
}
