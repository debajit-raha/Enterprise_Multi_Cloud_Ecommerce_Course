resource "google_pubsub_topic" "orders_outbox" {
  name                       = "orders-outbox"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_topic" "notifications_dispatch" {
  name                       = "notifications-dispatch"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_topic" "ecommerce_events" {
  name                       = "ecommerce-events"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_topic" "orders_outbox_dlq" {
  name                       = "orders-outbox-dlq"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_topic" "notifications_dispatch_dlq" {
  name                       = "notifications-dispatch-dlq"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_topic" "ecommerce_events_dlq" {
  name                       = "ecommerce-events-dlq"
  project                    = var.project_id
  labels                     = local.common_labels
  message_retention_duration = local.guardrails.pubsub_message_retention

  message_storage_policy {
    allowed_persistence_regions = [var.region]
    enforce_in_transit          = true
  }

  depends_on = [google_project_service.required]
}

resource "google_pubsub_subscription" "orders_outbox_worker" {
  name                       = "orders-outbox-worker"
  project                    = var.project_id
  topic                      = google_pubsub_topic.orders_outbox.id
  ack_deadline_seconds       = local.guardrails.pubsub_ack_deadline_seconds
  message_retention_duration = local.guardrails.pubsub_message_retention
  retain_acked_messages      = false
  enable_message_ordering    = false
  labels                     = local.common_labels

  expiration_policy {
    ttl = "2678400s"
  }

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.orders_outbox_dlq.id
    max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts
  }
}

resource "google_pubsub_subscription" "notifications_dispatch_worker" {
  name                       = "notifications-dispatch-worker"
  project                    = var.project_id
  topic                      = google_pubsub_topic.notifications_dispatch.id
  ack_deadline_seconds       = local.guardrails.pubsub_ack_deadline_seconds
  message_retention_duration = local.guardrails.pubsub_message_retention
  retain_acked_messages      = false
  enable_message_ordering    = false
  labels                     = local.common_labels

  expiration_policy {
    ttl = "2678400s"
  }

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.notifications_dispatch_dlq.id
    max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts
  }
}

resource "google_pubsub_subscription" "catalog_projection" {
  name                       = "catalog-projection"
  project                    = var.project_id
  topic                      = google_pubsub_topic.ecommerce_events.id
  ack_deadline_seconds       = local.guardrails.pubsub_ack_deadline_seconds
  message_retention_duration = local.guardrails.pubsub_message_retention
  retain_acked_messages      = false
  enable_message_ordering    = false
  labels                     = local.common_labels

  expiration_policy {
    ttl = "2678400s"
  }

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.ecommerce_events_dlq.id
    max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts
  }
}

resource "google_pubsub_subscription" "order_audit" {
  name                       = "order-audit"
  project                    = var.project_id
  topic                      = google_pubsub_topic.ecommerce_events.id
  ack_deadline_seconds       = local.guardrails.pubsub_ack_deadline_seconds
  message_retention_duration = local.guardrails.pubsub_message_retention
  retain_acked_messages      = false
  enable_message_ordering    = false
  labels                     = local.common_labels

  expiration_policy {
    ttl = "2678400s"
  }

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.ecommerce_events_dlq.id
    max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts
  }
}
