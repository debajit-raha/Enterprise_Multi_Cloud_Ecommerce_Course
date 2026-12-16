output "alb_security_group_id" { value = aws_security_group.alb.id }
output "internal_alb_security_group_id" { value = aws_security_group.internal_alb.id }
output "ecs_service_security_group_id" { value = aws_security_group.ecs_service.id }
output "rds_security_group_id" { value = aws_security_group.rds.id }
output "alb_https_ingress_cidrs" { value = var.alb_https_ingress_cidrs }
output "alb_http_redirect_enabled" { value = var.alb_http_redirect_enabled }
output "service_port" { value = var.service_port }
