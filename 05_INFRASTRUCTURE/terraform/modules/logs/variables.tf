variable "name_prefix" { type = string }
variable "log_group_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "retention_days" {
  type    = number
  default = 30
}
variable "kms_key_arn" {
  type    = string
  default = ""
}
variable "tags" {
  type    = map(string)
  default = {}
}
