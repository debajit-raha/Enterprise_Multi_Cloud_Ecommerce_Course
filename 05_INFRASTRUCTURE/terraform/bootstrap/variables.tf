variable "aws_account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "aws_account_id must be the approved 12-digit AWS account ID."
  }
}
variable "aws_region" {
  type    = string
  default = "us-east-1"
}
variable "project" {
  type    = string
  default = "ecommerce"
}
variable "environment" {
  type    = string
  default = "bootstrap"
}
variable "owner" {
  type    = string
  default = "course-platform"
}
variable "expiry" {
  type = string
  validation {
    condition     = can(regex("^(persistent|[0-9]{4}-[0-9]{2}-[0-9]{2})$", var.expiry))
    error_message = "expiry must be persistent or YYYY-MM-DD."
  }
}
variable "cost_center" {
  type    = string
  default = "ecom-course"
}
variable "data_class" {
  type    = string
  default = "internal"
}
variable "state_bucket_name" {
  type    = string
  default = ""
}
variable "state_admin_principals" {
  type    = list(string)
  default = []
}
variable "deletion_window_in_days" {
  type    = number
  default = 7
}
