variable "name_prefix" { type = string }
variable "aws_account_id" { type = string }
variable "aws_region" { type = string }
variable "vpc_id" { type = string }
variable "vpc_cidr" { type = string }
variable "private_subnet_ids" { type = list(string) }
variable "kms_key_arn" { type = string }
variable "internal_alb_listener_arn" { type = string }
variable "enable_edge" {
  type    = bool
  default = false
}
variable "enable_cloudfront" {
  type    = bool
  default = true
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
variable "enable_managed_common_rules" {
  type    = bool
  default = true
}
variable "access_log_retention_days" {
  type    = number
  default = 30
}
variable "tags" {
  type    = map(string)
  default = {}
}
