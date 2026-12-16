locals {
  db_services = toset(["order", "inventory", "payment", "invoice", "audit", "notification", "analytics"])

  common_environment = concat(
    [
      { name = "SERVER_PORT", value = tostring(var.service_port) },
      { name = "SPRING_PROFILES_ACTIVE", value = "aws" },
      { name = "AWS_REGION", value = var.aws_region }
    ],
    var.kafka_bootstrap_servers != "" ? [{ name = "KAFKA_BOOTSTRAP_SERVERS", value = var.kafka_bootstrap_servers }] : [],
    var.otel_exporter_otlp_traces_endpoint != "" ? [{ name = "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT", value = var.otel_exporter_otlp_traces_endpoint }] : [],
    var.vault_addr != "" ? [{ name = "VAULT_ADDR", value = var.vault_addr }] : [],
    var.consul_http_addr != "" ? [{ name = "CONSUL_HTTP_ADDR", value = var.consul_http_addr }] : []
  )

  service_environment = {
    for service in var.service_names : service => concat(
      local.common_environment,
      var.oauth_issuer_uri != "" ? [{ name = "OAUTH_ISSUER_URI", value = var.oauth_issuer_uri }] : [],
      [{ name = "OAUTH_AUDIENCE", value = "${service}-service" }],
      service == "order" && var.oauth_issuer_uri != "" ? [
        { name = "INVENTORY_BASE_URL", value = "http://inventory.${var.service_discovery_namespace}:${var.service_port}" },
        { name = "PAYMENT_BASE_URL", value = "http://payment.${var.service_discovery_namespace}:${var.service_port}" },
        { name = "SAGA_TOKEN_URI", value = "${trimsuffix(var.oauth_issuer_uri, "/")}/protocol/openid-connect/token" }
      ] : [],
      service == "invoice" && var.oauth_issuer_uri != "" ? [
        { name = "ORDER_SERVICE_BASE_URL", value = "http://order.${var.service_discovery_namespace}:${var.service_port}" },
        { name = "INVOICE_ORDER_TOKEN_URI", value = "${trimsuffix(var.oauth_issuer_uri, "/")}/protocol/openid-connect/token" }
      ] : [],
      service == "catalog" ? [
        { name = "CATALOG_DYNAMODB_REGION", value = var.aws_region },
        { name = "CATALOG_DYNAMODB_ENDPOINT", value = "https://dynamodb.${var.aws_region}.amazonaws.com" },
        { name = "CATALOG_DYNAMODB_ACCESS_KEY", value = "" },
        { name = "CATALOG_DYNAMODB_SECRET_KEY", value = "" },
        { name = "CATALOG_TABLE_NAME", value = var.dynamodb_table_name },
        { name = "CATALOG_AUTO_CREATE_TABLE", value = "false" }
      ] : [],
      contains(local.db_services, service) ? [
        { name = "DB_URL", value = "jdbc:postgresql://${var.rds_endpoint}:${var.rds_port}/${lookup(var.service_database_names, service, var.rds_db_name)}" }
      ] : [],
      service == "invoice" ? [
        { name = "INVOICE_STORAGE_REGION", value = var.aws_region },
        { name = "INVOICE_STORAGE_ENDPOINT", value = "https://s3.${var.aws_region}.amazonaws.com" },
        { name = "INVOICE_STORAGE_ACCESS_KEY", value = "" },
        { name = "INVOICE_STORAGE_SECRET_KEY", value = "" },
        { name = "INVOICE_STORAGE_BUCKET", value = var.invoice_bucket_name }
      ] : [],
      service == "audit" ? [
        { name = "AUDIT_ARCHIVE_REGION", value = var.aws_region },
        { name = "AUDIT_ARCHIVE_ENDPOINT", value = "https://s3.${var.aws_region}.amazonaws.com" },
        { name = "AUDIT_ARCHIVE_ACCESS_KEY", value = "" },
        { name = "AUDIT_ARCHIVE_SECRET_KEY", value = "" },
        { name = "AUDIT_ARCHIVE_BUCKET", value = var.audit_bucket_name },
        { name = "AUDIT_ARCHIVE_AUTO_CREATE_BUCKET", value = "false" }
      ] : [],
      var.vault_addr != "" ? [{ name = "VAULT_ROLE", value = "${service}-role" }] : [],
      [for k, v in lookup(var.extra_service_environment, service, {}) : { name = k, value = v }]
    )
  }

  service_secrets = {
    for service in var.service_names : service => concat(
      contains(local.db_services, service) && var.rds_master_secret_arn != "" ? [
        { name = "DB_USERNAME", valueFrom = "${var.rds_master_secret_arn}:username::" },
        { name = "DB_PASSWORD", valueFrom = "${var.rds_master_secret_arn}:password::" }
      ] : [],
      service == "payment" && var.payment_webhook_secret_arn != "" ? [
        { name = "PAYMENT_WEBHOOK_SECRET", valueFrom = var.payment_webhook_secret_arn }
      ] : [],
      service == "notification" && var.notification_receipt_secret_arn != "" ? [
        { name = "NOTIFICATION_RECEIPT_SECRET", valueFrom = var.notification_receipt_secret_arn }
      ] : [],
      [for k, v in lookup(var.extra_service_secrets, service, {}) : { name = k, valueFrom = v }]
    )
  }

  container_definitions = {
    for service in var.service_names : service => jsonencode([
      {
        name      = service
        image     = lookup(var.image_overrides, service, "${var.repository_urls[service]}:${lookup(var.image_tags, service, var.default_image_tag)}")
        essential = true
        portMappings = [{
          containerPort = var.service_port
          hostPort      = var.service_port
          protocol      = "tcp"
          appProtocol   = "http"
        }]
        environment = local.service_environment[service]
        secrets     = local.service_secrets[service]
        logConfiguration = {
          logDriver = "awslogs"
          options = {
            awslogs-group         = lookup(var.log_group_names, service, "/aws/ecs/${var.name_prefix}/${service}")
            awslogs-region        = var.aws_region
            awslogs-stream-prefix = service
            mode                  = "non-blocking"
            max-buffer-size       = "25m"
          }
        }
        linuxParameters = { initProcessEnabled = true }
        stopTimeout     = 30
      }
    ])
  }
}

resource "aws_ecs_cluster" "main" {
  name = "${var.name_prefix}-cluster"

  setting {
    name  = "containerInsights"
    value = var.container_insights ? "enabled" : "disabled"
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-cluster" })
}

resource "aws_ecs_cluster_capacity_providers" "main" {
  cluster_name       = aws_ecs_cluster.main.name
  capacity_providers = ["FARGATE"]

  default_capacity_provider_strategy {
    capacity_provider = "FARGATE"
    base              = 1
    weight            = 1
  }
}

resource "aws_service_discovery_private_dns_namespace" "main" {
  name        = var.service_discovery_namespace
  description = "Private service discovery namespace for ${var.name_prefix} ECS services"
  vpc         = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-service-discovery" })
}

resource "aws_service_discovery_service" "service" {
  for_each     = toset(var.service_names)
  name         = each.key
  namespace_id = aws_service_discovery_private_dns_namespace.main.id

  dns_config {
    namespace_id   = aws_service_discovery_private_dns_namespace.main.id
    routing_policy = "MULTIVALUE"
    dns_records {
      ttl  = 10
      type = "A"
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-discovery", service = each.key })
}

resource "aws_ecs_task_definition" "service" {
  for_each                 = toset(var.service_names)
  family                   = "${var.name_prefix}-${each.key}"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = var.task_cpu
  memory                   = var.task_memory
  execution_role_arn       = var.execution_role_arn
  task_role_arn            = var.task_role_arns[each.key]
  container_definitions    = local.container_definitions[each.key]

  lifecycle {
    precondition {
      condition     = var.kafka_bootstrap_servers != "" && var.oauth_issuer_uri != ""
      error_message = "Runtime tasks require non-empty kafka_bootstrap_servers and oauth_issuer_uri so services do not silently start against localhost placeholders."
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-taskdef", service = each.key })
}

resource "aws_ecs_service" "service" {
  for_each         = toset(var.service_names)
  name             = each.key
  cluster          = aws_ecs_cluster.main.id
  task_definition  = aws_ecs_task_definition.service[each.key].arn
  desired_count    = lookup(var.desired_counts, each.key, var.default_desired_count)
  launch_type      = "FARGATE"
  platform_version = "LATEST"

  health_check_grace_period_seconds  = var.attach_load_balancer ? 60 : null
  deployment_minimum_healthy_percent = 50
  deployment_maximum_percent         = 200
  enable_execute_command             = var.enable_execute_command
  wait_for_steady_state              = false
  propagate_tags                     = "SERVICE"

  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }

  network_configuration {
    subnets          = var.private_subnet_ids
    security_groups  = [var.ecs_service_security_group_id]
    assign_public_ip = false
  }

  dynamic "load_balancer" {
    for_each = var.attach_load_balancer ? [1] : []
    content {
      container_name   = each.key
      container_port   = var.service_port
      target_group_arn = var.target_group_arns[each.key]
    }
  }

  service_registries {
    registry_arn   = aws_service_discovery_service.service[each.key].arn
    container_name = each.key
    container_port = var.service_port
  }

  lifecycle {
    ignore_changes = [desired_count]
  }

  depends_on = [aws_ecs_cluster_capacity_providers.main]

  tags = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-service", service = each.key })
}

resource "aws_appautoscaling_target" "ecs" {
  for_each           = var.enable_autoscaling ? toset(var.service_names) : toset([])
  max_capacity       = var.max_capacity
  min_capacity       = var.min_capacity
  resource_id        = "service/${aws_ecs_cluster.main.name}/${aws_ecs_service.service[each.key].name}"
  scalable_dimension = "ecs:service:DesiredCount"
  service_namespace  = "ecs"
}

resource "aws_appautoscaling_policy" "cpu_target" {
  for_each           = var.enable_autoscaling ? toset(var.service_names) : toset([])
  name               = "${var.name_prefix}-${each.key}-cpu-target"
  policy_type        = "TargetTrackingScaling"
  resource_id        = aws_appautoscaling_target.ecs[each.key].resource_id
  scalable_dimension = aws_appautoscaling_target.ecs[each.key].scalable_dimension
  service_namespace  = aws_appautoscaling_target.ecs[each.key].service_namespace

  target_tracking_scaling_policy_configuration {
    target_value       = var.cpu_target_value
    scale_in_cooldown  = 300
    scale_out_cooldown = 60
    predefined_metric_specification {
      predefined_metric_type = "ECSServiceAverageCPUUtilization"
    }
  }
}

resource "aws_appautoscaling_policy" "alb_request_step" {
  for_each           = var.enable_autoscaling && var.attach_load_balancer ? toset(var.service_names) : toset([])
  name               = "${var.name_prefix}-${each.key}-alb-request-step"
  policy_type        = "StepScaling"
  resource_id        = aws_appautoscaling_target.ecs[each.key].resource_id
  scalable_dimension = aws_appautoscaling_target.ecs[each.key].scalable_dimension
  service_namespace  = aws_appautoscaling_target.ecs[each.key].service_namespace

  step_scaling_policy_configuration {
    adjustment_type         = "ChangeInCapacity"
    cooldown                = 120
    metric_aggregation_type = "Average"

    step_adjustment {
      metric_interval_lower_bound = tostring(var.alb_request_step_threshold)
      scaling_adjustment          = 2
    }
    step_adjustment {
      metric_interval_upper_bound = "0"
      metric_interval_lower_bound = "-1000"
      scaling_adjustment          = -1
    }
  }
}

resource "aws_cloudwatch_metric_alarm" "alb_request_high" {
  for_each            = var.enable_autoscaling && var.attach_load_balancer ? toset(var.service_names) : toset([])
  alarm_name          = "${var.name_prefix}-${each.key}-alb-requests-high"
  alarm_description   = "Scale out ${each.key} when ALB RequestCountPerTarget is above ${var.alb_request_step_threshold}"
  namespace           = "AWS/ApplicationELB"
  metric_name         = "RequestCountPerTarget"
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 2
  threshold           = var.alb_request_step_threshold
  comparison_operator = "GreaterThanThreshold"
  treat_missing_data  = "notBreaching"
  dimensions = {
    LoadBalancer = var.alb_arn_suffix
    TargetGroup  = lookup(var.target_group_arn_suffixes, each.key, "")
  }
  alarm_actions = [aws_appautoscaling_policy.alb_request_step[each.key].arn]
  tags          = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-alb-requests-high", service = each.key })
}
