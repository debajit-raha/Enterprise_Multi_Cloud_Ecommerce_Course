output "sns_topic_arn" { value = aws_sns_topic.alarms.arn }
output "alarm_count" {
  value = (
    length(aws_cloudwatch_metric_alarm.log_errors) +
    length(aws_cloudwatch_metric_alarm.alb_target_5xx) +
    length(aws_cloudwatch_metric_alarm.alb_unhealthy_hosts) +
    length(aws_cloudwatch_metric_alarm.ecs_cpu_high) +
    length(aws_cloudwatch_metric_alarm.ecs_memory_high) +
    length(aws_cloudwatch_metric_alarm.rds_cpu_high) +
    length(aws_cloudwatch_metric_alarm.rds_free_storage_low) +
    length(aws_cloudwatch_metric_alarm.dynamodb_throttles)
  )
}
output "log_metric_filter_count" { value = length(aws_cloudwatch_log_metric_filter.service_errors) }
output "dashboard_name" { value = var.enable_dashboard ? aws_cloudwatch_dashboard.runtime[0].dashboard_name : null }
output "dashboard_arn" { value = var.enable_dashboard ? aws_cloudwatch_dashboard.runtime[0].dashboard_arn : null }
output "alarm_names" {
  value = concat(
    [for a in aws_cloudwatch_metric_alarm.log_errors : a.alarm_name],
    [for a in aws_cloudwatch_metric_alarm.alb_target_5xx : a.alarm_name],
    [for a in aws_cloudwatch_metric_alarm.alb_unhealthy_hosts : a.alarm_name],
    [for a in aws_cloudwatch_metric_alarm.ecs_cpu_high : a.alarm_name],
    [for a in aws_cloudwatch_metric_alarm.ecs_memory_high : a.alarm_name],
    aws_cloudwatch_metric_alarm.rds_cpu_high[*].alarm_name,
    aws_cloudwatch_metric_alarm.rds_free_storage_low[*].alarm_name,
    aws_cloudwatch_metric_alarm.dynamodb_throttles[*].alarm_name
  )
}
output "otel_trace_env_hint" { value = "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT is injected when otel_exporter_otlp_traces_endpoint is set; X-Ray/ELK export needs an approved collector/OpenSearch layer" }
output "alarm_breakdown" {
  value = {
    log_errors          = length(aws_cloudwatch_metric_alarm.log_errors)
    alb_target_5xx      = length(aws_cloudwatch_metric_alarm.alb_target_5xx)
    alb_unhealthy_hosts = length(aws_cloudwatch_metric_alarm.alb_unhealthy_hosts)
    ecs_cpu_high        = length(aws_cloudwatch_metric_alarm.ecs_cpu_high)
    ecs_memory_high     = length(aws_cloudwatch_metric_alarm.ecs_memory_high)
    rds_cpu_high        = length(aws_cloudwatch_metric_alarm.rds_cpu_high)
    rds_free_storage    = length(aws_cloudwatch_metric_alarm.rds_free_storage_low)
    dynamodb_throttles  = length(aws_cloudwatch_metric_alarm.dynamodb_throttles)
  }
}
