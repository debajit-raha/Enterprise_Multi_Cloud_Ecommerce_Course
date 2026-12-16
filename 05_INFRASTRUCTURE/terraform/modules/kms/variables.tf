variable "name_prefix" { type = string }
variable "aws_account_id" { type = string }
variable "aws_region" { type = string }
variable "description" {
  type    = string
  default = "Platform KMS key for ECS logs, S3, DynamoDB, Secrets Manager"
}
variable "deletion_window_in_days" {
  type    = number
  default = 7
}
variable "additional_admin_principals" {
  type    = list(string)
  default = []
}
variable "tags" {
  type    = map(string)
  default = {}
}
