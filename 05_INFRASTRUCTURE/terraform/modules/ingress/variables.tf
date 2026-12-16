variable "name_prefix" { type = string }
variable "aws_account_id" { type = string }
variable "aws_region" { type = string }
variable "vpc_id" { type = string }
variable "public_subnet_ids" { type = list(string) }
variable "private_subnet_ids" { type = list(string) }
variable "alb_security_group_id" { type = string }
variable "internal_alb_security_group_id" { type = string }
variable "kms_key_arn" { type = string }
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "service_port" {
  type    = number
  default = 8080
}
variable "health_check_path" {
  type    = string
  default = "/health/live"
}
variable "service_path_prefixes" {
  type = map(string)
  default = {
    catalog      = "/v1/products"
    order        = "/v1/orders"
    inventory    = "/v1/inventory"
    payment      = "/v1/payments"
    invoice      = "/v1/invoices"
    audit        = "/v1/audit/records"
    notification = "/v1/notifications"
    analytics    = "/v1/analytics"
  }
}
variable "enable_internal_alb" {
  type    = bool
  default = false
}
variable "enable_public_alb" {
  type    = bool
  default = false
}
variable "public_certificate_arn" {
  type    = string
  default = ""
}
variable "public_tls_policy" {
  type    = string
  default = "ELBSecurityPolicy-TLS13-1-2-2021-06"
}
variable "enable_alb_access_logs" {
  type    = bool
  default = true
}
variable "enable_deletion_protection" {
  type    = bool
  default = false
}
variable "access_logs_retention_days" {
  type    = number
  default = 30
}
variable "tags" {
  type    = map(string)
  default = {}
}
