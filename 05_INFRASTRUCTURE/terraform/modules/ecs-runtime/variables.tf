variable "name_prefix" { type = string }
variable "aws_region" { type = string }
variable "vpc_id" { type = string }
variable "private_subnet_ids" { type = list(string) }
variable "ecs_service_security_group_id" { type = string }
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "service_port" {
  type    = number
  default = 8080
}
variable "repository_urls" { type = map(string) }
variable "default_image_tag" {
  type    = string
  default = "bootstrap"
}
variable "image_tags" {
  type    = map(string)
  default = {}
}
variable "image_overrides" {
  type    = map(string)
  default = {}
}
variable "execution_role_arn" { type = string }
variable "task_role_arns" { type = map(string) }
variable "log_group_names" { type = map(string) }
variable "target_group_arns" { type = map(string) }
variable "target_group_arn_suffixes" { type = map(string) }
variable "attach_load_balancer" {
  type    = bool
  default = false
}
variable "alb_arn_suffix" {
  type    = string
  default = ""
}
variable "service_discovery_namespace" {
  type    = string
  default = "ecom.internal"
}
variable "container_insights" {
  type    = bool
  default = true
}
variable "enable_execute_command" {
  type    = bool
  default = false
}
variable "default_desired_count" {
  type    = number
  default = 1
}
variable "desired_counts" {
  type    = map(number)
  default = {}
}
variable "task_cpu" {
  type    = string
  default = "512"
}
variable "task_memory" {
  type    = string
  default = "1024"
}
variable "enable_autoscaling" {
  type    = bool
  default = true
}
variable "min_capacity" {
  type    = number
  default = 1
}
variable "max_capacity" {
  type    = number
  default = 4
}
variable "cpu_target_value" {
  type    = number
  default = 60
}
variable "alb_request_step_threshold" {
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
variable "rds_endpoint" {
  type    = string
  default = ""
}
variable "rds_port" {
  type    = number
  default = 5432
}
variable "rds_db_name" {
  type    = string
  default = "ecommerce"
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
variable "rds_master_secret_arn" {
  type    = string
  default = ""
}
variable "dynamodb_table_name" {
  type    = string
  default = ""
}
variable "invoice_bucket_name" {
  type    = string
  default = "invoice-documents"
}
variable "audit_bucket_name" {
  type    = string
  default = "audit-archive"
}
variable "payment_webhook_secret_arn" {
  type    = string
  default = ""
}
variable "notification_receipt_secret_arn" {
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
variable "extra_service_environment" {
  type    = map(map(string))
  default = {}
}
variable "extra_service_secrets" {
  type    = map(map(string))
  default = {}
}
variable "tags" {
  type    = map(string)
  default = {}
}
