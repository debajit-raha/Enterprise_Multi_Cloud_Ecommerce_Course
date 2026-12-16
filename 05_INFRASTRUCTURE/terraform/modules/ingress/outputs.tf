output "target_group_arns" { value = { for name, tg in aws_lb_target_group.service : name => tg.arn } }
output "target_group_arn_suffixes" { value = { for name, tg in aws_lb_target_group.service : name => tg.arn_suffix } }
output "target_group_count" { value = length(aws_lb_target_group.service) }
output "internal_alb_arn" { value = var.enable_internal_alb ? aws_lb.internal[0].arn : null }
output "internal_alb_arn_suffix" { value = var.enable_internal_alb ? aws_lb.internal[0].arn_suffix : null }
output "internal_alb_dns_name" { value = var.enable_internal_alb ? aws_lb.internal[0].dns_name : null }
output "internal_alb_listener_arn" { value = local.internal_listener_arn }
output "internal_alb_scheme" { value = var.enable_internal_alb ? aws_lb.internal[0].internal : null }
output "public_alb_arn" { value = var.enable_public_alb ? aws_lb.public[0].arn : null }
output "public_alb_arn_suffix" { value = var.enable_public_alb ? aws_lb.public[0].arn_suffix : null }
output "public_alb_dns_name" { value = var.enable_public_alb ? aws_lb.public[0].dns_name : null }
output "public_alb_https_listener_arn" { value = local.public_https_listener }
output "public_alb_tls_policy" { value = var.enable_public_alb ? aws_lb_listener.public_https[0].ssl_policy : null }
output "public_alb_scheme" { value = var.enable_public_alb ? aws_lb.public[0].internal : null }
output "alb_access_logs_bucket" { value = local.access_logs_enabled ? aws_s3_bucket.alb_logs[0].bucket : null }
output "alb_access_logs_enabled" { value = local.access_logs_enabled }
output "load_balancer_attachments_enabled" { value = local.any_alb_enabled }
output "service_path_prefixes" { value = { for service in var.service_names : service => lookup(var.service_path_prefixes, service, "/${service}") } }
output "internal_listener_rule_count" { value = length(aws_lb_listener_rule.internal_service) }
output "public_listener_rule_count" { value = length(aws_lb_listener_rule.public_service) }
