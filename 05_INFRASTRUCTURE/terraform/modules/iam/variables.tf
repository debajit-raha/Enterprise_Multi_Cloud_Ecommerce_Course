variable "name_prefix" { type = string }
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "ecr_repository_arns" { type = map(string) }
variable "log_group_arns" { type = map(string) }
variable "kms_key_arn" { type = string }
variable "dynamodb_table_arn" { type = string }
variable "db_secret_arn" { type = string }
variable "invoice_bucket_arn" { type = string }
variable "audit_bucket_arn" { type = string }
variable "payment_webhook_secret_arn" { type = string }
variable "notification_receipt_secret_arn" { type = string }
variable "tags" {
  type    = map(string)
  default = {}
}
