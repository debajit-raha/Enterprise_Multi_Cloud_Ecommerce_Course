variable "aws_account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "aws_account_id must be the approved 12-digit AWS account ID for aws-dev."
  }
}
variable "aws_region" {
  type    = string
  default = "us-east-1"
}
variable "environment" {
  type    = string
  default = "aws-dev"
}
variable "project" {
  type    = string
  default = "ecommerce"
}
variable "owner" {
  type    = string
  default = "course-platform"
}
variable "expiry" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", var.expiry))
    error_message = "expiry must be the approved teardown date YYYY-MM-DD."
  }
}
variable "cost_center" {
  type    = string
  default = "ecom-course"
}
variable "data_class" {
  type    = string
  default = "synthetic"
}
variable "vpc_cidr" {
  type    = string
  default = "10.20.0.0/16"
}
variable "availability_zones" {
  type    = list(string)
  default = ["us-east-1a", "us-east-1b"]
}
variable "public_subnet_cidrs" {
  type    = list(string)
  default = ["10.20.10.0/24", "10.20.11.0/24"]
}
variable "private_subnet_cidrs" {
  type    = list(string)
  default = ["10.20.20.0/24", "10.20.21.0/24"]
}
variable "enable_nat_gateway" {
  type    = bool
  default = false
}
variable "single_nat_gateway" {
  type    = bool
  default = true
}
variable "enable_interface_endpoints" {
  type    = bool
  default = false
}
variable "enable_flow_logs" {
  type    = bool
  default = true
}
variable "flow_logs_retention_days" {
  type    = number
  default = 30
}
variable "alb_https_ingress_cidrs" {
  type    = list(string)
  default = ["0.0.0.0/0"]
}
variable "alb_http_redirect_enabled" {
  type    = bool
  default = true
}
variable "service_port" {
  type    = number
  default = 8080
}
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "ecr_max_image_count" {
  type    = number
  default = 10
}
variable "dynamodb_table_suffix" {
  type    = string
  default = "catalog"
}
variable "dynamodb_point_in_time_recovery_enabled" {
  type    = bool
  default = true
}
variable "dynamodb_deletion_protection_enabled" {
  type    = bool
  default = false
}
variable "dynamodb_stream_enabled" {
  type    = bool
  default = true
}
variable "rds_instance_class" {
  type    = string
  default = "db.t4g.micro"
}
variable "rds_allocated_storage" {
  type    = number
  default = 20
}
variable "rds_engine_version" {
  type    = string
  default = "16"
}
variable "rds_db_name" {
  type    = string
  default = "ecommerce"
}
variable "rds_multi_az" {
  type    = bool
  default = false
}
variable "rds_backup_retention_period" {
  type    = number
  default = 1
}
variable "rds_deletion_protection" {
  type    = bool
  default = false
}
variable "rds_skip_final_snapshot" {
  type    = bool
  default = true
}
variable "buckets" {
  type = map(object({
    versioning     = bool
    force_destroy  = bool
    lifecycle_days = number
  }))
  default = {
    "invoice-documents" = { versioning = true, force_destroy = true, lifecycle_days = 90 }
    "audit-archive"     = { versioning = true, force_destroy = true, lifecycle_days = 365 }
    "flink-checkpoints" = { versioning = true, force_destroy = true, lifecycle_days = 30 }
  }
}
variable "log_retention_days" {
  type    = number
  default = 30
}
variable "placeholder_secret_names" {
  type    = list(string)
  default = ["payment-webhook-secret", "notification-receipt-secret"]
}

# Reference 46 runtime/ingress/observability (all cost-bearing surfaces default OFF)
variable "enable_runtime" {
  type    = bool
  default = false
}
variable "enable_internal_alb" {
  type    = bool
  default = false
}
variable "enable_public_alb" {
  type    = bool
  default = false
}
variable "enable_edge_full_profile" {
  type    = bool
  default = false
}
variable "enable_cloudfront" {
  type    = bool
  default = true
}
variable "public_alb_certificate_arn" {
  type    = string
  default = ""
}
variable "keycloak_issuer_uri" {
  type    = string
  default = ""
}
variable "keycloak_audience" {
  type    = string
  default = "ecommerce-api"
}
variable "edge_required_scopes" {
  type    = list(string)
  default = []
}
variable "api_throttle_rate_limit" {
  type    = number
  default = 50
}
variable "api_throttle_burst_limit" {
  type    = number
  default = 100
}
variable "waf_rate_limit" {
  type    = number
  default = 2000
}
variable "waf_evaluation_window_sec" {
  type    = number
  default = 300
}
variable "critical_route_prefix" {
  type    = string
  default = "/v1/payments"
}
variable "critical_waf_rate_limit" {
  type    = number
  default = 200
}
variable "enable_waf_managed_rules" {
  type    = bool
  default = true
}
variable "runtime_default_image_tag" {
  type    = string
  default = "bootstrap"
}
variable "runtime_image_tags" {
  type    = map(string)
  default = {}
}
variable "runtime_image_overrides" {
  type    = map(string)
  default = {}
}
variable "runtime_default_desired_count" {
  type    = number
  default = 1
}
variable "runtime_desired_counts" {
  type    = map(number)
  default = {}
}
variable "runtime_task_cpu" {
  type    = string
  default = "512"
}
variable "runtime_task_memory" {
  type    = string
  default = "1024"
}
variable "runtime_enable_autoscaling" {
  type    = bool
  default = true
}
variable "runtime_min_capacity" {
  type    = number
  default = 1
}
variable "runtime_max_capacity" {
  type    = number
  default = 4
}
variable "runtime_cpu_target_value" {
  type    = number
  default = 60
}
variable "runtime_alb_request_step_threshold" {
  type    = number
  default = 50
}
variable "kafka_bootstrap_servers" {
  type    = string
  default = ""
}
variable "oauth_issuer_uri" {
  type    = string
  default = ""
}
variable "otel_exporter_otlp_traces_endpoint" {
  type    = string
  default = ""
}
variable "vault_addr" {
  type    = string
  default = ""
}
variable "consul_http_addr" {
  type    = string
  default = ""
}
variable "service_database_names" {
  type = map(string)
  default = {
    order        = "orders"
    inventory    = "inventory"
    payment      = "payments"
    invoice      = "invoices"
    audit        = "audit"
    notification = "notifications"
    analytics    = "analytics"
  }
}
variable "runtime_extra_service_environment" {
  type    = map(map(string))
  default = {}
}
variable "runtime_extra_service_secrets" {
  type    = map(map(string))
  default = {}
}
variable "alarm_email" {
  type    = string
  default = ""
}
variable "enable_observability_alarms" {
  type    = bool
  default = true
}
variable "enable_observability_dashboard" {
  type    = bool
  default = true
}
