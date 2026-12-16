variable "name_prefix" { type = string }
variable "aws_region" { type = string }
variable "kms_key_arn" { type = string }
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "log_group_names" { type = map(string) }
variable "ecs_cluster_name" { type = string }
variable "alb_arn_suffix" {
  type    = string
  default = ""
}
variable "target_group_arn_suffixes" {
  type    = map(string)
  default = {}
}
variable "rds_instance_id" {
  type    = string
  default = ""
}
variable "dynamodb_table_name" {
  type    = string
  default = ""
}
variable "alarm_email" {
  type    = string
  default = ""
}
variable "enable_alarms" {
  type    = bool
  default = true
}
variable "enable_dashboard" {
  type    = bool
  default = true
}
variable "enable_alb_alarms" {
  type    = bool
  default = false
}
variable "enable_log_metric_filters" {
  type    = bool
  default = true
}
variable "ecs_cpu_alarm_threshold" {
  type    = number
  default = 80
}
variable "ecs_memory_alarm_threshold" {
  type    = number
  default = 80
}
variable "alb_5xx_alarm_threshold" {
  type    = number
  default = 5
}
variable "rds_cpu_alarm_threshold" {
  type    = number
  default = 80
}
variable "rds_free_storage_alarm_bytes" {
  type    = number
  default = 2147483648
}
variable "tags" {
  type    = map(string)
  default = {}
}
