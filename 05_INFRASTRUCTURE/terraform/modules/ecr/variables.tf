variable "name_prefix" { type = string }
variable "service_names" {
  type    = list(string)
  default = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
}
variable "image_tag_mutability" {
  type    = string
  default = "IMMUTABLE"
}
variable "scan_on_push" {
  type    = bool
  default = true
}
variable "kms_key_arn" {
  type    = string
  default = ""
}
variable "max_image_count" {
  type    = number
  default = 10
}
variable "tags" {
  type    = map(string)
  default = {}
}
