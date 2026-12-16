locals {
  alb_alarms_enabled = var.enable_alarms && var.enable_alb_alarms

  service_alb_5xx_metrics = local.alb_alarms_enabled ? [
    for service in var.service_names : [
      "AWS/ApplicationELB", "HTTPCode_Target_5XX_Count",
      "LoadBalancer", var.alb_arn_suffix,
      "TargetGroup", lookup(var.target_group_arn_suffixes, service, "")
    ]
  ] : []

  service_cpu_metrics = [
    for service in var.service_names : [
      "AWS/ECS", "CPUUtilization",
      "ClusterName", var.ecs_cluster_name,
      "ServiceName", service
    ]
  ]

  service_memory_metrics = [
    for service in var.service_names : [
      "AWS/ECS", "MemoryUtilization",
      "ClusterName", var.ecs_cluster_name,
      "ServiceName", service
    ]
  ]

  service_log_error_metrics = [
    for service in var.service_names : [
      "Ecommerce/Logs", "${service}-errors"
    ]
  ]

  dashboard_widgets = concat(
    [{
      type   = "metric"
      x      = 0
      y      = 0
      width  = 12
      height = 6
      properties = {
        title   = "ECS CPU utilization by service"
        region  = var.aws_region
        view    = "timeSeries"
        stat    = "Average"
        period  = 60
        metrics = local.service_cpu_metrics
      }
    }],
    [{
      type   = "metric"
      x      = 12
      y      = 0
      width  = 12
      height = 6
      properties = {
        title   = "ECS memory utilization by service"
        region  = var.aws_region
        view    = "timeSeries"
        stat    = "Average"
        period  = 60
        metrics = local.service_memory_metrics
      }
    }],
    local.alb_alarms_enabled ? [{
      type   = "metric"
      x      = 0
      y      = 6
      width  = 12
      height = 6
      properties = {
        title   = "ALB target 5xx by service"
        region  = var.aws_region
        view    = "timeSeries"
        stat    = "Sum"
        period  = 60
        metrics = local.service_alb_5xx_metrics
      }
    }] : [],
    var.enable_log_metric_filters ? [{
      type   = "metric"
      x      = 12
      y      = 6
      width  = 12
      height = 6
      properties = {
        title   = "Application ERROR log lines by service"
        region  = var.aws_region
        view    = "timeSeries"
        stat    = "Sum"
        period  = 300
        metrics = local.service_log_error_metrics
      }
    }] : [],
    var.dynamodb_table_name != "" ? [{
      type   = "metric"
      x      = 0
      y      = 12
      width  = 12
      height = 6
      properties = {
        title  = "DynamoDB catalog throttles and system errors"
        region = var.aws_region
        view   = "timeSeries"
        stat   = "Sum"
        period = 60
        metrics = [
          ["AWS/DynamoDB", "ThrottledRequests", "TableName", var.dynamodb_table_name],
          ["AWS/DynamoDB", "SystemErrors", "TableName", var.dynamodb_table_name]
        ]
      }
    }] : [],
    var.rds_instance_id != "" ? [{
      type   = "metric"
      x      = 12
      y      = 12
      width  = 12
      height = 6
      properties = {
        title  = "RDS PostgreSQL CPU, memory and connections"
        region = var.aws_region
        view   = "timeSeries"
        stat   = "Average"
        period = 60
        metrics = [
          ["AWS/RDS", "CPUUtilization", "DBInstanceIdentifier", var.rds_instance_id],
          ["AWS/RDS", "FreeableMemory", "DBInstanceIdentifier", var.rds_instance_id],
          ["AWS/RDS", "DatabaseConnections", "DBInstanceIdentifier", var.rds_instance_id]
        ]
      }
    }] : []
  )
}

resource "aws_sns_topic" "alarms" {
  name              = "${var.name_prefix}-runtime-alarms"
  kms_master_key_id = var.kms_key_arn != "" ? var.kms_key_arn : null
  tags              = merge(var.tags, { Name = "${var.name_prefix}-runtime-alarms" })
}

resource "aws_sns_topic_subscription" "email" {
  count     = var.alarm_email != "" ? 1 : 0
  topic_arn = aws_sns_topic.alarms.arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

resource "aws_cloudwatch_log_metric_filter" "service_errors" {
  for_each       = var.enable_log_metric_filters ? toset(var.service_names) : toset([])
  name           = "${var.name_prefix}-${each.key}-error-lines"
  log_group_name = lookup(var.log_group_names, each.key, "/aws/ecs/${var.name_prefix}/${each.key}")
  pattern        = "ERROR"

  metric_transformation {
    name          = "${each.key}-errors"
    namespace     = "Ecommerce/Logs"
    value         = "1"
    default_value = "0"
  }
}

resource "aws_cloudwatch_metric_alarm" "log_errors" {
  for_each            = var.enable_alarms && var.enable_log_metric_filters ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-log-errors"
  alarm_description   = "ERROR lines observed in ${each.key} CloudWatch logs"
  namespace           = "Ecommerce/Logs"
  metric_name         = "${each.key}-errors"
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = [aws_sns_topic.alarms.arn]
  ok_actions          = [aws_sns_topic.alarms.arn]
  tags                = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-log-errors", service = each.key })
}

resource "aws_cloudwatch_metric_alarm" "alb_target_5xx" {
  for_each            = local.alb_alarms_enabled ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-alb-target-5xx"
  alarm_description   = "ALB target 5xx responses for ${each.key} exceeded threshold"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "HTTPCode_Target_5XX_Count"
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 2
  threshold           = var.alb_5xx_alarm_threshold
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions = {
    LoadBalancer = var.alb_arn_suffix
    TargetGroup  = lookup(var.target_group_arn_suffixes, each.key, "")
  }
  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-alb-target-5xx", service = each.key })
}

resource "aws_cloudwatch_metric_alarm" "alb_unhealthy_hosts" {
  for_each            = local.alb_alarms_enabled ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-unhealthy-hosts"
  alarm_description   = "Unhealthy targets for ${each.key} target group"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "UnHealthyHostCount"
  statistic           = "Maximum"
  period              = 60
  evaluation_periods  = 2
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  dimensions = {
    LoadBalancer = var.alb_arn_suffix
    TargetGroup  = lookup(var.target_group_arn_suffixes, each.key, "")
  }
  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-unhealthy-hosts", service = each.key })
}

resource "aws_cloudwatch_metric_alarm" "ecs_cpu_high" {
  for_each            = var.enable_alarms ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-ecs-cpu-high"
  alarm_description   = "ECS service ${each.key} CPU utilization above threshold"
  namespace           = "AWS/ECS"
  metric_name         = "CPUUtilization"
  statistic           = "Average"
  period              = 60
  evaluation_periods  = 2
  threshold           = var.ecs_cpu_alarm_threshold
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions = {
    ClusterName = var.ecs_cluster_name
    ServiceName = each.key
  }
  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-ecs-cpu-high", service = each.key })
}

resource "aws_cloudwatch_metric_alarm" "ecs_memory_high" {
  for_each            = var.enable_alarms ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-ecs-memory-high"
  alarm_description   = "ECS service ${each.key} memory utilization above threshold"
  namespace           = "AWS/ECS"
  metric_name         = "MemoryUtilization"
  statistic           = "Average"
  period              = 60
  evaluation_periods  = 2
  threshold           = var.ecs_memory_alarm_threshold
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions = {
    ClusterName = var.ecs_cluster_name
    ServiceName = each.key
  }
  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-ecs-memory-high", service = each.key })
}

resource "aws_cloudwatch_metric_alarm" "rds_cpu_high" {
  count               = var.enable_alarms && var.rds_instance_id != "" ? 1 : 0
  alarm_name          = "${var.name_prefix}-rds-cpu-high"
  alarm_description   = "RDS PostgreSQL CPU utilization above threshold"
  namespace           = "AWS/RDS"
  metric_name         = "CPUUtilization"
  statistic           = "Average"
  period              = 60
  evaluation_periods  = 2
  threshold           = var.rds_cpu_alarm_threshold
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions          = { DBInstanceIdentifier = var.rds_instance_id }
  alarm_actions       = [aws_sns_topic.alarms.arn]
  ok_actions          = [aws_sns_topic.alarms.arn]
  tags                = merge(var.tags, { Name = "${var.name_prefix}-rds-cpu-high" })
}

resource "aws_cloudwatch_metric_alarm" "rds_free_storage_low" {
  count               = var.enable_alarms && var.rds_instance_id != "" ? 1 : 0
  alarm_name          = "${var.name_prefix}-rds-free-storage-low"
  alarm_description   = "RDS PostgreSQL free storage below threshold"
  namespace           = "AWS/RDS"
  metric_name         = "FreeStorageSpace"
  statistic           = "Average"
  period              = 300
  evaluation_periods  = 1
  threshold           = var.rds_free_storage_alarm_bytes
  comparison_operator = "LessThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions          = { DBInstanceIdentifier = var.rds_instance_id }
  alarm_actions       = [aws_sns_topic.alarms.arn]
  ok_actions          = [aws_sns_topic.alarms.arn]
  tags                = merge(var.tags, { Name = "${var.name_prefix}-rds-free-storage-low" })
}

resource "aws_cloudwatch_metric_alarm" "dynamodb_throttles" {
  count               = var.enable_alarms && var.dynamodb_table_name != "" ? 1 : 0
  alarm_name          = "${var.name_prefix}-dynamodb-throttles"
  alarm_description   = "DynamoDB catalog table throttled requests"
  namespace           = "AWS/DynamoDB"
  metric_name         = "ThrottledRequests"
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 1
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  dimensions          = { TableName = var.dynamodb_table_name }
  alarm_actions       = [aws_sns_topic.alarms.arn]
  ok_actions          = [aws_sns_topic.alarms.arn]
  tags                = merge(var.tags, { Name = "${var.name_prefix}-dynamodb-throttles" })
}

resource "aws_cloudwatch_dashboard" "runtime" {
  count          = var.enable_dashboard ? 1 : 0
  dashboard_name = "${var.name_prefix}-runtime"
  dashboard_body = jsonencode({ widgets = local.dashboard_widgets })
}
