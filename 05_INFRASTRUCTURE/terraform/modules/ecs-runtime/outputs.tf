output "runtime_enabled" { value = true }
output "cluster_id" { value = aws_ecs_cluster.main.id }
output "cluster_name" { value = aws_ecs_cluster.main.name }
output "cluster_arn" { value = aws_ecs_cluster.main.arn }
output "service_discovery_namespace_id" { value = aws_service_discovery_private_dns_namespace.main.id }
output "service_discovery_namespace_name" { value = aws_service_discovery_private_dns_namespace.main.name }
output "service_discovery_service_arns" { value = { for name, svc in aws_service_discovery_service.service : name => svc.arn } }
output "task_definition_arns" { value = { for name, td in aws_ecs_task_definition.service : name => td.arn } }
output "service_arns" { value = { for name, svc in aws_ecs_service.service : name => svc.arn } }
output "service_names" { value = [for name, svc in aws_ecs_service.service : svc.name] }
output "service_count" { value = length(aws_ecs_service.service) }
output "desired_counts" { value = { for name in var.service_names : name => lookup(var.desired_counts, name, var.default_desired_count) } }
output "assign_public_ip" { value = false }
output "deployment_circuit_breaker_rollback" { value = true }
output "autoscaling_target_count" { value = length(aws_appautoscaling_target.ecs) }
output "target_tracking_policy_count" { value = length(aws_appautoscaling_policy.cpu_target) }
output "step_scaling_policy_count" { value = length(aws_appautoscaling_policy.alb_request_step) }
output "alb_request_alarm_count" { value = length(aws_cloudwatch_metric_alarm.alb_request_high) }
output "container_insights_enabled" { value = var.container_insights }
output "kafka_bootstrap_servers_configured" { value = var.kafka_bootstrap_servers != "" }
output "service_internal_urls" {
  value = {
    for service in var.service_names : service => "http://${service}.${var.service_discovery_namespace}:${var.service_port}"
  }
}
output "keycloak_token_uri" { value = var.oauth_issuer_uri != "" ? "${trimsuffix(var.oauth_issuer_uri, "/")}/protocol/openid-connect/token" : "" }
