variable "name_prefix" { type = string }
variable "secret_names" {
  type    = list(string)
  default = []
}
variable "kms_key_arn" { type = string }
variable "recovery_window_in_days" {
  type    = number
  default = 7
}
variable "tags" {
  type    = map(string)
  default = {}
}
