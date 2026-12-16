variable "name_prefix" { type = string }
variable "aws_account_id" { type = string }
variable "kms_key_arn" { type = string }
variable "buckets" {
  type = map(object({
    versioning     = bool
    force_destroy  = bool
    lifecycle_days = number
  }))
}
variable "tags" {
  type    = map(string)
  default = {}
}
