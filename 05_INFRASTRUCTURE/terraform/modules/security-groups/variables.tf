variable "name_prefix" { type = string }
variable "vpc_id" { type = string }
variable "vpc_cidr" { type = string }
variable "alb_https_ingress_cidrs" {
  type    = list(string)
  default = ["0.0.0.0/0"]
}
variable "alb_http_redirect_enabled" {
  type    = bool
  default = true
}
variable "service_port" {
  type    = number
  default = 8080
}
variable "tags" {
  type    = map(string)
  default = {}
}
