variable "name_prefix" { type = string }
variable "table_suffix" {
  type    = string
  default = "catalog"
}
variable "kms_key_arn" { type = string }
variable "point_in_time_recovery_enabled" {
  type    = bool
  default = true
}
variable "deletion_protection_enabled" {
  type    = bool
  default = false
}
variable "stream_enabled" {
  type    = bool
  default = true
}
variable "tags" {
  type    = map(string)
  default = {}
}
