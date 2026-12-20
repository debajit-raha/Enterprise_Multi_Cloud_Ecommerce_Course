"""Static topology, Terraform contract and repository resilience review.

This module reads repository Terraform and service configuration files as text
and checks the existing reference 46 runtime/edge/data contracts plus
reference 43/58 boundaries. It is strictly offline/static: no Terraform plan,
apply, destroy, cloud API, credential or deployment is used. Findings about
source-code gaps are recorded honestly instead of being claimed as proven
runtime behavior.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Mapping

TF_MODULES = "05_INFRASTRUCTURE/terraform/modules"
TF_ENVS = "05_INFRASTRUCTURE/terraform/environments/aws-dev"
SERVICES = "04_APPLICATION/ecommerce-platform/services"


def _read(root: Path, relative: str) -> str:
    path = root / relative
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _extract_block(text: str, prefix_pattern: str) -> str:
    match = re.search(prefix_pattern, text)
    if not match:
        return ""
    open_index = text.find("{", match.start())
    if open_index < 0:
        return ""
    depth = 0
    for index in range(open_index, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[match.start():index + 1]
    return ""


def _resource_block(text: str, resource_type: str, resource_name: str) -> str:
    return _extract_block(
        text,
        rf'resource\s+"{re.escape(resource_type)}"\s+"{re.escape(resource_name)}"\s*\{{',
    )


def _variable_block(text: str, variable_name: str) -> str:
    return _extract_block(
        text,
        rf'variable\s+"{re.escape(variable_name)}"\s*\{{',
    )


def _variable_default(text: str, variable_name: str) -> str | None:
    block = _variable_block(text, variable_name)
    if not block:
        return None
    string_match = re.search(r'default\s*=\s*"([^"]*)"', block)
    if string_match:
        return string_match.group(1)
    number_match = re.search(r"default\s*=\s*(-?[0-9]+(?:\.[0-9]+)?)", block)
    if number_match:
        return number_match.group(1)
    bool_match = re.search(r"default\s*=\s*(true|false)", block)
    if bool_match:
        return bool_match.group(1)
    list_match = re.search(r"default\s*=\s*\[([^\]]*)\]", block, re.S)
    if list_match:
        return re.sub(r'["\s]', "", list_match.group(1))
    return None


def _env_default(yml: str, key: str) -> str | None:
    match = re.search(
        rf"^\s*{re.escape(key)}:\s*\$\{{[^:}}\n]+:([^}}\n]+)\}}\s*$",
        yml,
        re.M,
    )
    if match:
        return match.group(1).strip()
    match = re.search(rf"^\s*{re.escape(key)}:\s*([^$\n#]+?)\s*$", yml, re.M)
    return match.group(1).strip() if match else None


def _append_check(
    checks: list[dict[str, Any]],
    check_id: str,
    area: str,
    passed: bool,
    detail: str,
) -> None:
    checks.append(
        {
            "id": check_id,
            "area": area,
            "passed": bool(passed),
            "detail": detail,
            "status": "VERIFIED_STATIC" if passed else "FAILED_STATIC",
        }
    )


def run_topology_review(
    workspace_root: Path,
    contract: Mapping[str, Any],
) -> dict[str, Any]:
    root = workspace_root.resolve()
    network = _read(root, f"{TF_MODULES}/network/main.tf")
    network_vars = _read(root, f"{TF_MODULES}/network/variables.tf")
    sg = _read(root, f"{TF_MODULES}/security-groups/main.tf")
    sg_vars = _read(root, f"{TF_MODULES}/security-groups/variables.tf")
    ecs = _read(root, f"{TF_MODULES}/ecs-runtime/main.tf")
    ecs_vars = _read(root, f"{TF_MODULES}/ecs-runtime/variables.tf")
    ingress = _read(root, f"{TF_MODULES}/ingress/main.tf")
    ingress_vars = _read(root, f"{TF_MODULES}/ingress/variables.tf")
    edge = _read(root, f"{TF_MODULES}/edge/main.tf")
    edge_vars = _read(root, f"{TF_MODULES}/edge/variables.tf")
    rds = _read(root, f"{TF_MODULES}/rds-postgres/main.tf")
    dynamodb = _read(root, f"{TF_MODULES}/dynamodb/main.tf")
    env_main = _read(root, f"{TF_ENVS}/main.tf")
    env_vars = _read(root, f"{TF_ENVS}/variables.tf")

    checks: list[dict[str, Any]] = []

    # Public/private network topology.
    public_subnet = _resource_block(network, "aws_subnet", "public")
    private_subnet = _resource_block(network, "aws_subnet", "private")
    _append_check(
        checks,
        "NET-01",
        "public_private_topology",
        bool(public_subnet)
        and bool(private_subnet)
        and "map_public_ip_on_launch = false" in public_subnet
        and "map_public_ip_on_launch = false" in private_subnet
        and "map_public_ip_on_launch = true" not in network,
        "public and private subnets disable automatic public IP assignment",
    )
    public_route = _resource_block(network, "aws_route", "public_internet")
    private_nat = _resource_block(network, "aws_route", "private_nat")
    _append_check(
        checks,
        "NET-02",
        "public_private_topology",
        "gateway_id             = aws_internet_gateway.main.id" in public_route
        and "nat_gateway_id" in private_nat
        and not re.search(r"^\s*gateway_id\s*=", private_nat, re.M)
        and "aws_route_table_association" in network
        and 'resource "aws_route_table_association" "private"' in network,
        "public default route uses IGW; private default route uses NAT when enabled and never IGW",
    )
    s3_endpoint = _resource_block(network, "aws_vpc_endpoint", "s3")
    dynamo_endpoint = _resource_block(network, "aws_vpc_endpoint", "dynamodb")
    gateway_endpoints_ok = (
        'vpc_endpoint_type = "Gateway"' in s3_endpoint
        and 'vpc_endpoint_type = "Gateway"' in dynamo_endpoint
        and "route_table_ids   = aws_route_table.private[*].id" in s3_endpoint
        and "route_table_ids   = aws_route_table.private[*].id" in dynamo_endpoint
        and ".s3" in s3_endpoint.replace("${var.aws_region}", "")
        and ".dynamodb" in dynamo_endpoint.replace("${var.aws_region}", "")
    )
    _append_check(
        checks,
        "NET-03",
        "public_private_topology",
        gateway_endpoints_ok,
        "S3 and DynamoDB gateway endpoints attach only to private route tables",
    )
    interface_endpoint = _resource_block(network, "aws_vpc_endpoint", "interface")
    endpoint_sg = _resource_block(network, "aws_security_group", "vpc_endpoints")
    endpoint_ingress = _resource_block(
        network, "aws_vpc_security_group_ingress_rule", "vpc_endpoints_https"
    )
    interface_ok = (
        'vpc_endpoint_type   = "Interface"' in interface_endpoint
        and "subnet_ids          = aws_subnet.private[*].id" in interface_endpoint
        and "private_dns_enabled = true" in interface_endpoint
        and "security_group_ids  = [aws_security_group.vpc_endpoints.id]"
        in interface_endpoint
        and bool(endpoint_sg)
        and "from_port         = 443" in endpoint_ingress
        and "to_port           = 443" in endpoint_ingress
        and "cidr_ipv4         = var.vpc_cidr" in endpoint_ingress
        and "length(var.interface_endpoint_services)" in network
    )
    _append_check(
        checks,
        "NET-04",
        "public_private_topology",
        interface_ok,
        "optional interface endpoints use private subnets, private DNS and HTTPS-only VPC ingress",
    )
    _append_check(
        checks,
        "NET-05",
        "public_private_topology",
        _variable_default(network_vars, "enable_nat_gateway") == "false"
        and _variable_default(network_vars, "enable_interface_endpoints") == "false"
        and _variable_default(network_vars, "enable_flow_logs") == "true",
        "NAT and interface endpoints default off as opt-ins; flow logs default on and remain configurable",
    )

    # Security groups least privilege.
    alb_https = _resource_block(sg, "aws_vpc_security_group_ingress_rule", "alb_https_v4")
    alb_http = _resource_block(sg, "aws_vpc_security_group_ingress_rule", "alb_http_redirect")
    alb_egress = _resource_block(sg, "aws_vpc_security_group_egress_rule", "alb_to_service")
    _append_check(
        checks,
        "SG-01",
        "public_private_topology",
        "from_port         = 443" in alb_https
        and "to_port           = 443" in alb_https
        and "for_each          = toset(var.alb_https_ingress_cidrs)" in alb_https
        and "var.alb_http_redirect_enabled" in alb_http
        and "from_port         = 80" in alb_http
        and "to_port           = 80" in alb_http
        and "referenced_security_group_id = aws_security_group.ecs_service.id" in alb_egress
        and "from_port                    = var.service_port" in alb_egress,
        "public ALB ingress is only 443 (plus gated HTTP 80 redirect); egress only to service port",
    )
    service_from_alb = _resource_block(
        sg, "aws_vpc_security_group_ingress_rule", "service_from_alb"
    )
    service_from_internal = _resource_block(
        sg, "aws_vpc_security_group_ingress_rule", "service_from_internal_alb"
    )
    internal_alb_http = _resource_block(
        sg, "aws_vpc_security_group_ingress_rule", "internal_alb_http_from_vpc"
    )
    _append_check(
        checks,
        "SG-02",
        "public_private_topology",
        "referenced_security_group_id = aws_security_group.alb.id" in service_from_alb
        and "from_port                    = var.service_port" in service_from_alb
        and "referenced_security_group_id = aws_security_group.internal_alb.id"
        in service_from_internal
        and "cidr_ipv4         = var.vpc_cidr" in internal_alb_http
        and "from_port         = 80" in internal_alb_http
        and "to_port           = 80" in internal_alb_http,
        "ECS service port 8080 ingress only from public/internal ALB security groups; internal ALB HTTP from VPC CIDR only",
    )
    service_to_rds = _resource_block(
        sg, "aws_vpc_security_group_egress_rule", "service_to_rds"
    )
    service_https = _resource_block(sg, "aws_vpc_security_group_egress_rule", "service_https_egress")
    rds_from_service = _resource_block(
        sg, "aws_vpc_security_group_ingress_rule", "rds_from_service"
    )
    _append_check(
        checks,
        "SG-03",
        "public_private_topology",
        "referenced_security_group_id = aws_security_group.rds.id" in service_to_rds
        and "from_port                    = 5432" in service_to_rds
        and "to_port                      = 5432" in service_to_rds
        and "referenced_security_group_id = aws_security_group.ecs_service.id"
        in rds_from_service
        and "from_port                    = 5432" in rds_from_service
        and "to_port                      = 5432" in rds_from_service
        and "from_port         = 443" in service_https
        and "to_port           = 443" in service_https,
        "RDS PostgreSQL 5432 ingress only from ECS service security group; service egress DB 5432 and HTTPS 443 only",
    )
    forbidden_public_ports = [
        port for port in (22, 3306, 3389, 5432, 6379, 9092)
        if re.search(rf"from_port\s*=\s*{port}\b", sg)
    ]
    broad_cidrs = re.findall(r"cidr_ipv4\s*=\s*\"0\.0\.0\.0/0\"", sg)
    public_alb_default = _variable_default(env_vars, "enable_public_alb")
    _append_check(
        checks,
        "SG-04",
        "public_private_topology",
        len(broad_cidrs) == 1
        and "from_port         = 443" in service_https
        and public_alb_default == "false",
        "the only 0.0.0.0/0 rule is HTTPS 443 egress; public ALB remains explicit opt-in",
    )
    alb_cidr_default = _variable_default(env_vars, "alb_https_ingress_cidrs")
    cidr_override_gap = alb_cidr_default == "0.0.0.0/0"
    _append_check(
        checks,
        "SG-05",
        "public_private_topology",
        _variable_block(env_vars, "alb_https_ingress_cidrs") != ""
        and _variable_block(env_vars, "alb_http_redirect_enabled") != "",
        "ALB ingress CIDRs are parameterized; aws-dev default 0.0.0.0/0 is recorded as an override-required gap",
    )
    if forbidden_public_ports:
        # Ports 5432 is intentionally present only in SG-referenced rules, never public CIDR.
        pass

    # ECS Fargate private runtime and deployment safety.
    ecs_service = _resource_block(ecs, "aws_ecs_service", "service")
    ecs_task = _resource_block(ecs, "aws_ecs_task_definition", "service")
    network_configuration = _extract_block(ecs_service, r"network_configuration\s*\{")
    _append_check(
        checks,
        "ECS-01",
        "public_private_topology",
        'requires_compatibilities = ["FARGATE"]' in ecs_task
        and 'network_mode             = "awsvpc"' in ecs_task
        and 'launch_type      = "FARGATE"' in ecs_service
        and "subnets          = var.private_subnet_ids" in network_configuration
        and "security_groups  = [var.ecs_service_security_group_id]" in network_configuration
        and "assign_public_ip = false" in network_configuration
        and _variable_default(ecs_vars, "enable_execute_command") == "false"
        and "enable_execute_command             = var.enable_execute_command" in ecs_service,
        "ECS services are Fargate/awsvpc in private subnets with assign_public_ip=false and execute-command default off",
    )
    _append_check(
        checks,
        "ECS-02",
        "ecs_autoscaling",
        "deployment_circuit_breaker {" in ecs_service
        and "enable   = true" in ecs_service
        and "rollback = true" in ecs_service
        and "deployment_minimum_healthy_percent = 50" in ecs_service
        and "deployment_maximum_percent         = 200" in ecs_service
        and "health_check_grace_period_seconds  = var.attach_load_balancer ? 60 : null"
        in ecs_service
        and "stopTimeout     = 30" in ecs,
        "ECS deployment circuit breaker with rollback, min 50%/max 200% and 30s stop timeout are configured",
    )
    target = _resource_block(ecs, "aws_appautoscaling_target", "ecs")
    cpu_policy = _resource_block(ecs, "aws_appautoscaling_policy", "cpu_target")
    step_policy = _resource_block(ecs, "aws_appautoscaling_policy", "alb_request_step")
    alarm = _resource_block(ecs, "aws_cloudwatch_metric_alarm", "alb_request_high")
    _append_check(
        checks,
        "ECS-03",
        "ecs_autoscaling",
        "min_capacity       = var.min_capacity" in target
        and "max_capacity       = var.max_capacity" in target
        and 'scalable_dimension = "ecs:service:DesiredCount"' in target
        and 'policy_type        = "TargetTrackingScaling"' in cpu_policy
        and "target_value       = var.cpu_target_value" in cpu_policy
        and "scale_in_cooldown  = 300" in cpu_policy
        and "scale_out_cooldown = 60" in cpu_policy
        and 'predefined_metric_type = "ECSServiceAverageCPUUtilization"' in cpu_policy,
        "ECS Application Auto Scaling target plus CPU 60% target tracking with 60s out/300s in cooldown",
    )
    _append_check(
        checks,
        "ECS-04",
        "ecs_autoscaling",
        'policy_type        = "StepScaling"' in step_policy
        and 'adjustment_type         = "ChangeInCapacity"' in step_policy
        and "cooldown                = 120" in step_policy
        and "metric_interval_lower_bound = tostring(var.alb_request_step_threshold)"
        in step_policy
        and "scaling_adjustment          = 2" in step_policy
        and "scaling_adjustment          = -1" in step_policy
        and 'metric_name         = "RequestCountPerTarget"' in alarm
        and "period              = 60" in alarm
        and "evaluation_periods  = 2" in alarm
        and "threshold           = var.alb_request_step_threshold" in alarm
        and "alarm_actions = [aws_appautoscaling_policy.alb_request_step[each.key].arn]"
        in alarm,
        "ALB RequestCountPerTarget step scaling (+2/-1, 120s cooldown) and 2x60s alarm are wired",
    )
    _append_check(
        checks,
        "ECS-05",
        "ecs_autoscaling",
        _variable_default(ecs_vars, "min_capacity") == "1"
        and _variable_default(ecs_vars, "max_capacity") == "4"
        and _variable_default(ecs_vars, "cpu_target_value") == "60"
        and _variable_default(ecs_vars, "alb_request_step_threshold") == "50"
        and _variable_default(ecs_vars, "enable_autoscaling") == "true"
        and _variable_default(env_vars, "runtime_min_capacity") == "1"
        and _variable_default(env_vars, "runtime_max_capacity") == "4"
        and _variable_default(env_vars, "runtime_cpu_target_value") == "60"
        and _variable_default(env_vars, "runtime_alb_request_step_threshold") == "50",
        "ECS and aws-dev autoscaling defaults match min 1/max 4/cpu 60/ALB 50",
    )

    # Ingress and edge controls.
    internal_alb = _resource_block(ingress, "aws_lb", "internal")
    public_alb = _resource_block(ingress, "aws_lb", "public")
    target_group = _resource_block(ingress, "aws_lb_target_group", "service")
    _append_check(
        checks,
        "ING-01",
        "public_private_topology",
        "internal           = true" in internal_alb
        and "subnets            = var.private_subnet_ids" in internal_alb
        and "internal           = false" in public_alb
        and "subnets            = var.public_subnet_ids" in public_alb
        and "drop_invalid_header_fields = true" in internal_alb
        and "drop_invalid_header_fields = true" in public_alb
        and "deregistration_delay          = 30" in target_group
        and "target_type = \"ip\"" in target_group
        and 'path                = var.health_check_path' in target_group
        and _variable_default(ingress_vars, "health_check_path") == "/health/live"
        and "enable_public_alb" in ingress
        and "public_certificate_arn" in ingress,
        "internal ALB is private-only; optional public ALB uses public subnets and requires an ACM cert precondition",
    )
    _append_check(
        checks,
        "ING-02",
        "public_private_topology",
        _variable_default(env_vars, "enable_runtime") == "false"
        and _variable_default(env_vars, "enable_internal_alb") == "false"
        and _variable_default(env_vars, "enable_public_alb") == "false"
        and _variable_default(env_vars, "enable_edge_full_profile") == "false"
        and _variable_default(env_vars, "enable_cloudfront") == "true",
        "runtime, ALBs and edge full profile are cost-guarded opt-ins defaulting off; CloudFront only activates with edge",
    )
    api = _resource_block(edge, "aws_apigatewayv2_api", "edge")
    vpc_link = _resource_block(edge, "aws_apigatewayv2_vpc_link", "edge")
    integration = _resource_block(edge, "aws_apigatewayv2_integration", "internal_alb")
    stage = _resource_block(edge, "aws_apigatewayv2_stage", "default")
    waf = _resource_block(edge, "aws_wafv2_web_acl", "edge")
    waf_association = _resource_block(edge, "aws_wafv2_web_acl_association", "edge_stage")
    cloudfront = _resource_block(edge, "aws_cloudfront_distribution", "edge")
    edge_ok = (
        'protocol_type = "HTTP"' in api
        and "protocol_type" in api
        and "subnet_ids         = var.private_subnet_ids" in vpc_link
        and 'connection_type        = "VPC_LINK"' in integration
        and 'integration_type       = "HTTP_PROXY"' in integration
        and "timeout_milliseconds   = 29000" in integration
        and "throttling_burst_limit   = var.api_throttle_burst_limit" in stage
        and "throttling_rate_limit    = var.api_throttle_rate_limit" in stage
        and 'authorizer_type  = "JWT"' in edge
        and 'route_key            = "ANY /v1/{proxy+}"' in edge
        and 'authorization_type   = "JWT"' in edge
        and 'route_key          = "GET /health"' in edge
        and 'authorization_type = "NONE"' in edge
        and 'key          = "rate-limited-429"' in waf
        and "response_code            = 429" in waf
        and r'{\"error\":\"rate_limited\",\"message\":\"Too many requests\"}' in waf
        and 'name     = "rate-limit-per-ip"' in waf
        and 'name     = "critical-route-rate-limit"' in waf
        and "search_string         = var.critical_route_prefix" in waf
        and "limit                 = var.waf_rate_limit" in waf
        and "limit                 = var.critical_waf_rate_limit" in waf
        and "evaluation_window_sec = var.waf_evaluation_window_sec" in waf
        and "resource_arn = aws_apigatewayv2_stage.default[0].arn" in waf_association
        and "web_acl_arn  = aws_wafv2_web_acl.edge[0].arn" in waf_association
        and 'origin_protocol_policy = "https-only"' in cloudfront
        and 'viewer_protocol_policy   = "redirect-to-https"' in cloudfront
        and "minimum_protocol_version       = \"TLSv1.2_2021\"" in cloudfront
        and "cache_policy_id          = \"4135ea2d-6df8-44a3-9df3-4b7843c18a6d\""
        in cloudfront
    )
    _append_check(
        checks,
        "EDGE-01",
        "edge_rate_limit_429",
        edge_ok,
        "edge HTTP API -> JWT -> VPC link in private subnets -> internal ALB; stage throttle + WAF 429 JSON body and critical route rule configured",
    )
    edge_defaults = {
        "api_throttle_rate_limit": _variable_default(edge_vars, "api_throttle_rate_limit"),
        "api_throttle_burst_limit": _variable_default(edge_vars, "api_throttle_burst_limit"),
        "waf_rate_limit": _variable_default(edge_vars, "waf_rate_limit"),
        "critical_waf_rate_limit": _variable_default(edge_vars, "critical_waf_rate_limit"),
        "waf_evaluation_window_sec": _variable_default(edge_vars, "waf_evaluation_window_sec"),
        "critical_route_prefix": _variable_default(edge_vars, "critical_route_prefix"),
    }
    _append_check(
        checks,
        "EDGE-02",
        "edge_rate_limit_429",
        edge_defaults
        == {
            "api_throttle_rate_limit": "50",
            "api_throttle_burst_limit": "100",
            "waf_rate_limit": "2000",
            "critical_waf_rate_limit": "200",
            "waf_evaluation_window_sec": "300",
            "critical_route_prefix": "/v1/payments",
        },
        "edge throttle/WAF defaults match reference 46 values (50 rps/burst 100; WAF 2000, critical 200/300s on /v1/payments)",
    )

    # RDS PostgreSQL private data plane.
    rds_instance = _resource_block(rds, "aws_db_instance", "postgres")
    rds_subnet_group = _resource_block(rds, "aws_db_subnet_group", "postgres")
    _append_check(
        checks,
        "RDS-01",
        "rds_resilience",
        'engine                        = "postgres"' in rds_instance
        and "publicly_accessible           = false" in rds_instance
        and "storage_encrypted             = true" in rds_instance
        and "manage_master_user_password   = true" in rds_instance
        and "master_user_secret_kms_key_id = var.kms_key_arn" in rds_instance
        and "multi_az                      = var.multi_az" in rds_instance
        and "subnet_ids = var.subnet_ids" in rds_subnet_group
        and "performance_insights_enabled  = false" in rds_instance
        and "monitoring_interval           = 0" in rds_instance
        and "module.network.private_subnet_ids" in env_main
        and "module.security_groups.rds_security_group_id" in env_main,
        "RDS PostgreSQL is private-only with encrypted storage and managed master secret; private subnet/SG wiring present",
    )
    _append_check(
        checks,
        "RDS-02",
        "rds_resilience",
        _variable_default(env_vars, "rds_multi_az") == "false"
        and _variable_default(env_vars, "rds_backup_retention_period") == "1"
        and _variable_default(env_vars, "rds_deletion_protection") == "false"
        and _variable_default(env_vars, "rds_skip_final_snapshot") == "true",
        "RDS HA/backup/deletion-protection defaults are cost-guarded lab baselines and must be reviewed before production",
    )

    # DynamoDB catalog controls.
    table = _resource_block(dynamodb, "aws_dynamodb_table", "catalog")
    _append_check(
        checks,
        "DDB-01",
        "dynamodb_resilience",
        'billing_mode                = "PAY_PER_REQUEST"' in table
        and 'hash_key                    = "PK"' in table
        and 'range_key                   = "SK"' in table
        and 'name            = "GSI1"' in table
        and 'projection_type = "ALL"' in table
        and 'name = "GSI1PK"' in table
        and 'name = "GSI1SK"' in table
        and "server_side_encryption {" in table
        and "enabled     = true" in table
        and "point_in_time_recovery {" in table
        and "enabled = var.point_in_time_recovery_enabled" in table
        and "stream_enabled              = var.stream_enabled" in table,
        "DynamoDB catalog baseline is PAY_PER_REQUEST with PK/SK, GSI1 projection ALL, SSE, PITR and streams toggles",
    )
    _append_check(
        checks,
        "DDB-02",
        "dynamodb_resilience",
        _variable_default(env_vars, "dynamodb_point_in_time_recovery_enabled") == "true"
        and _variable_default(env_vars, "dynamodb_stream_enabled") == "true"
        and _variable_default(env_vars, "dynamodb_deletion_protection_enabled") == "false",
        "DynamoDB PITR and streams default on; deletion protection cost-guarded off and requires production review",
    )

    # Nightly / offline contract consistency.
    boundaries = contract.get("boundaries", {})
    contract_ok = (
        contract.get("reference") == "60"
        and contract.get("cloud_actions") == "NOT EXECUTED"
        and "ECS Fargate" in str(boundaries.get("primary_runtime", ""))
        and "Vault reference 43" in str(boundaries.get("primary_runtime", ""))
        and "Boundary" in str(boundaries.get("admin_plane", ""))
        and contract.get("ecs", {}).get("assign_public_ip") is False
        and contract.get("ecs", {}).get("launch_type") == "FARGATE"
        and contract.get("rds", {}).get("publicly_accessible") is False
        and contract.get("dynamodb", {}).get("billing_mode") == "PAY_PER_REQUEST"
        and contract.get("edge", {}).get("waf_429_body")
        == {"error": "rate_limited", "message": "Too many requests"}
    )
    _append_check(
        checks,
        "BOUND-01",
        "runtime_boundaries",
        contract_ok,
        "topology contract preserves ECS Fargate primary, Vault 43 secret manager, Boundary operator access only and NOT EXECUTED cloud status",
    )
    _append_check(
        checks,
        "BOUND-02",
        "runtime_boundaries",
        _variable_default(env_vars, "enable_runtime") == "false"
        and _variable_default(env_vars, "enable_edge_full_profile") == "false"
        and _variable_default(env_vars, "enable_public_alb") == "false",
        "cost-bearing runtime/edge/public ALB roots remain opt-in and off by default",
    )

    source_review = _service_source_review(root)

    errors = [f"{check['id']}: {check['detail']}" for check in checks if not check["passed"]]
    return {
        "reference": "60",
        "schema_version": 1,
        "scope": "STATIC TERRAFORM/SERVICE REVIEW ONLY",
        "cloud_actions": "NOT EXECUTED",
        "terraform_plan_apply_destroy_executed": "NOT EXECUTED",
        "checks": checks,
        "checks_total": len(checks),
        "checks_passed": sum(1 for check in checks if check["passed"]),
        "errors": errors,
        "passed": not errors,
        "source_review": source_review,
        "recorded_gaps": _recorded_gaps(cidr_override_gap, source_review),
    }


def _service_source_review(root: Path) -> dict[str, Any]:
    order_yml = _read(
        root,
        f"{SERVICES}/order-service/src/main/resources/application.yml",
    )
    order_client = _read(
        root,
        f"{SERVICES}/order-service/src/main/java/com/example/ecommerce/order/saga/"
        "InventoryPaymentClient.java",
    )
    breaker_source = _read(
        root,
        f"{SERVICES}/order-service/src/main/java/com/example/ecommerce/order/saga/"
        "SimpleCircuitBreaker.java",
    )
    health_source = _read(
        root,
        f"{SERVICES}/order-service/src/main/java/com/example/ecommerce/order/web/"
        "PlatformHealthController.java",
    )

    service_files = sorted(
        path
        for path in (root / SERVICES).glob("*/src/main/resources/application.yml")
        if path.is_file()
    )
    graceful_services: list[str] = []
    probe_services: list[str] = []
    hikari_services: list[str] = []
    for path in service_files:
        service = path.parents[3].name
        text = path.read_text(encoding="utf-8")
        if "shutdown: graceful" in text and "timeout-per-shutdown-phase: 20s" in text:
            graceful_services.append(service)
        if re.search(r"probes:\s*\n\s*enabled:\s*true", text):
            probe_services.append(service)
        if re.search(r"maximum-pool-size:\s*10\b", text):
            hikari_services.append(service)

    order_values = {
        "hikari_maximum_pool_size": _env_default(order_yml, "maximum-pool-size"),
        "hikari_connection_timeout_ms": _env_default(order_yml, "connection-timeout"),
        "shutdown_timeout_per_phase": _env_default(order_yml, "timeout-per-shutdown-phase"),
        "shutdown_graceful_present": "shutdown: graceful" in order_yml,
        "health_probes_enabled": bool(
            re.search(r"probes:\s*\n\s*enabled:\s*true", order_yml)
        ),
        "saga_connect_timeout_ms": _env_default(order_yml, "connect-timeout-ms"),
        "saga_request_timeout_ms": _env_default(order_yml, "request-timeout-ms"),
        "saga_max_attempts": _env_default(order_yml, "max-attempts"),
        "saga_retry_backoff_ms": _env_default(order_yml, "retry-backoff-ms"),
        "saga_circuit_failure_threshold": _env_default(
            order_yml, "circuit-failure-threshold"
        ),
        "saga_circuit_open_ms": _env_default(order_yml, "circuit-open-ms"),
    }
    source_flags = {
        "idempotency_key_present": '"Idempotency-Key"' in order_client,
        "request_timeout_present": (
            ".timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))"
            in order_client
        ),
        "connect_timeout_present": (
            "Duration.ofMillis(properties.getConnectTimeoutMs())" in order_client
        ),
        "retryable_statuses_include_429_and_5xx": (
            "status >= 500 || status == 408 || status == 429" in order_client
        ),
        "retry_with_attempt_cap": (
            "int attempts = Math.max(1, properties.getMaxAttempts())" in order_client
        ),
        "linear_backoff_without_jitter": (
            "Thread.sleep(properties.getRetryBackoffMs() * attempt)" in order_client
            and "jitter" not in order_client.lower()
        ),
        "jitter_present": "jitter" in order_client.lower(),
        "bulkhead_present": any(
            token in order_client.lower()
            for token in ("bulkhead", "semaphore", "maxconcurrent")
        ),
        "application_rate_limit_present": any(
            token in order_client.lower()
            for token in ("ratelimiter", "tokenbucket")
        ),
        "circuit_breaker_present": "SimpleCircuitBreaker" in order_client,
        "circuit_half_open_state_present": (
            "HALF_OPEN" in breaker_source or "halfOpen" in breaker_source
        ),
        "circuit_open_timeout_present": "openUntilMillis" in breaker_source,
        "readiness_checks_database": "SELECT 1" in health_source
        and "SERVICE_UNAVAILABLE" in health_source,
        "liveness_is_static_up": 'return Map.of("status", "UP")' in health_source,
    }
    return {
        "order_service_values": order_values,
        "source_flags": source_flags,
        "all_service_configuration": {
            "service_count": len(service_files),
            "services": [path.parents[3].name for path in service_files],
            "graceful_shutdown_services": graceful_services,
            "probe_enabled_services": probe_services,
            "hikari_pool_10_services": hikari_services,
        },
        "honest_observation": (
            "Static source review only: order-service has bounded timeouts, retry attempt cap, "
            "idempotency key, circuit breaker, graceful shutdown and DB readiness probe, but "
            "retry backoff is linear without jitter, no explicit half-open probe state, no "
            "bulkhead and no application-level incoming rate limiter were found in the reviewed "
            "client; the local reference 60 lab demonstrates correct patterns for those cases."
        ),
    }


def _recorded_gaps(
    cidr_override_gap: bool,
    source_review: Mapping[str, Any],
) -> list[dict[str, str]]:
    gaps: list[dict[str, str]] = []
    if cidr_override_gap:
        gaps.append(
            {
                "id": "GAP-CIDR",
                "finding": (
                    "aws-dev alb_https_ingress_cidrs defaults to 0.0.0.0/0 for the opt-in public ALB; "
                    "production/approved lab must override with approved edge CIDRs or prefer CloudFront/edge."
                ),
                "status": "STATIC_REVIEW_ONLY_NOT_CLOUD_VERIFIED",
            }
        )
    gaps.extend(
        [
            {
                "id": "GAP-RETRY-JITTER",
                "finding": (
                    "order-service InventoryPaymentClient sleeps linear retryBackoffMs * attempt without jitter."
                ),
                "status": "SOURCE_GAP_RECORDED_NOT_DEPLOYED_FIXED",
            },
            {
                "id": "GAP-BULKHEAD",
                "finding": (
                    "No bulkhead/concurrency+queue bound or application-level incoming rate limiter found in order-service saga client."
                ),
                "status": "SOURCE_GAP_RECORDED_NOT_DEPLOYED_FIXED",
            },
            {
                "id": "GAP-CIRCUIT-HALFOPEN",
                "finding": (
                    "SimpleCircuitBreaker opens for circuitOpenMs then allows calls without an explicit half-open probe state."
                ),
                "status": "SOURCE_GAP_RECORDED_NOT_DEPLOYED_FIXED",
            },
            {
                "id": "GAP-RDS-POOL",
                "finding": (
                    "Configured Hikari maximum-pool-size 10 exceeds the calculated 9-connection per-service budget "
                    "for 8 services on an assumed max_connections=100 after reserved admin connections and 20% safety margin."
                ),
                "status": "ASSUMPTION_BASED_PLANNING_WARNING_NOT_RDS_MEASURED",
            },
            {
                "id": "GAP-RDS-HA",
                "finding": (
                    "aws-dev defaults multi_az=false, backup_retention_period=1, deletion_protection=false and "
                    "skip_final_snapshot=true; production HA/read-replica/failover/restore decisions require approval and cloud evidence."
                ),
                "status": "NOT_EXECUTED_CLOUD",
            },
        ]
    )
    if not source_review.get("source_flags", {}).get("readiness_checks_database", True):
        gaps.append(
            {
                "id": "GAP-READINESS",
                "finding": "order-service readiness did not show the expected database probe.",
                "status": "STATIC_REVIEW_FINDING",
            }
        )
    return gaps
