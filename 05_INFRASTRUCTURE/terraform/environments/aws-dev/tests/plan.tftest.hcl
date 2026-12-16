mock_provider "aws" {}

variables {
  aws_account_id = "111122223333"
  aws_region     = "us-east-1"
  expiry         = "2026-12-31"
  owner          = "course-platform"
  cost_center    = "ecom-course"
  data_class     = "synthetic"
}

run "default_plan_is_cost_guarded_and_private" {
  command = plan
  assert {
    condition     = output.nat_gateway_count == 0
    error_message = "Default plan must not create NAT gateways without cost approval."
  }
  assert {
    condition     = output.interface_endpoint_count == 0
    error_message = "Default plan must not create interface endpoints without cost approval."
  }
  assert {
    condition     = alltrue([for value in output.public_subnets_assign_public_ip : value == false])
    error_message = "Public subnets must not auto-assign public IPs."
  }
  assert {
    condition     = alltrue([for value in output.private_subnets_assign_public_ip : value == false])
    error_message = "Private subnets must not auto-assign public IPs."
  }
  assert {
    condition     = output.rds_publicly_accessible == false
    error_message = "RDS must never be publicly accessible."
  }
  assert {
    condition     = output.rds_storage_encrypted == true
    error_message = "RDS storage must be encrypted."
  }
  assert {
    condition     = output.rds_skip_final_snapshot == true
    error_message = "Disposable lab RDS default must allow clean teardown without final snapshot."
  }
  assert {
    condition     = output.dynamodb_stream_enabled == true
    error_message = "Catalog DynamoDB stream must be enabled for outbox/future streaming."
  }
  assert {
    condition     = output.ecr_repository_count == 8
    error_message = "ECR must create one repository for each of the 8 services."
  }
  assert {
    condition     = output.bucket_count == 3
    error_message = "S3 module must create invoice, audit and flink buckets."
  }
  assert {
    condition     = alltrue([for blocked in values(output.bucket_public_access_blocked) : blocked == true])
    error_message = "All S3 buckets must block public access."
  }
  assert {
    condition     = output.log_group_count == 8
    error_message = "Logs module must create one log group per service."
  }
  assert {
    condition     = output.secret_count == 2
    error_message = "Secrets module must create two placeholder secret containers."
  }
  assert {
    condition     = output.flow_logs_enabled == true
    error_message = "VPC flow logs must be enabled by default."
  }
}

run "nat_and_interface_endpoints_are_explicit_opt_in" {
  command = plan
  variables {
    enable_nat_gateway         = true
    single_nat_gateway         = true
    enable_interface_endpoints = true
  }
  assert {
    condition     = output.nat_gateway_count == 1
    error_message = "single_nat_gateway should create exactly one NAT gateway when enabled."
  }
  assert {
    condition     = output.interface_endpoint_count == 6
    error_message = "Interface endpoints should be created for the six default services when enabled."
  }
}

run "reject_invalid_account_id" {
  command = plan
  variables {
    aws_account_id = "12345"
  }
  expect_failures = [var.aws_account_id]
}

run "reject_invalid_expiry" {
  command = plan
  variables {
    expiry = "persistent"
  }
  expect_failures = [var.expiry]
}

run "runtime_cost_surfaces_default_off" {
  command = plan
  assert {
    condition     = output.runtime_enabled == false && output.runtime_service_count == 0
    error_message = "Reference 46 runtime must be opt-in; default plan must not create ECS services."
  }
  assert {
    condition     = output.edge_enabled == false && output.observability_alarm_count == 0
    error_message = "Default plan must not create edge API/WAF/CloudFront or observability resources."
  }
  assert {
    condition     = output.internal_alb_enabled == false && output.public_alb_enabled == false
    error_message = "Default plan must not create ALBs."
  }
}

run "runtime_private_without_alb_stays_private_and_cost_guarded" {
  command = plan
  variables {
    enable_runtime          = true
    kafka_bootstrap_servers = "bootstrap.example:9092"
    oauth_issuer_uri        = "https://keycloak.example/realms/ecommerce"
  }
  assert {
    condition     = output.runtime_service_count == 8
    error_message = "Runtime must define one ECS service per business service."
  }
  assert {
    condition     = output.runtime_assign_public_ip == false
    error_message = "ECS tasks must never receive public IPs."
  }
  assert {
    condition     = output.runtime_deployment_circuit_breaker_rollback == true
    error_message = "ECS deployment circuit breaker must roll back failed deployments."
  }
  assert {
    condition     = output.internal_alb_enabled == false && output.public_alb_enabled == false
    error_message = "ALBs must remain opt-in when enable_runtime is true."
  }
  assert {
    condition     = output.alb_access_logs_enabled == false && output.target_group_count == 8
    error_message = "No ALB access-log bucket should be created without an ALB; target groups remain ready."
  }
  assert {
    condition     = output.runtime_autoscaling_target_count == 8 && output.runtime_target_tracking_policy_count == 8
    error_message = "CPU target-tracking autoscaling must be configured for all 8 services."
  }
  assert {
    condition     = output.runtime_step_scaling_policy_count == 0 && output.runtime_alb_request_alarm_count == 0
    error_message = "ALB request step scaling must not be created when no ALB is attached."
  }
  assert {
    condition     = output.observability_log_metric_filter_count == 8 && output.observability_alarm_count == 27
    error_message = "Observability must create 8 log metric filters and 27 non-ALB alarms (8 log + 8 CPU + 8 memory + RDS CPU/storage + DynamoDB)."
  }
}

run "runtime_private_internal_alb_with_alarms" {
  command = plan
  variables {
    enable_runtime                = true
    enable_internal_alb           = true
    kafka_bootstrap_servers       = "bootstrap.example:9092"
    oauth_issuer_uri              = "https://keycloak.example/realms/ecommerce"
    runtime_default_desired_count = 1
  }
  assert {
    condition     = output.internal_alb_enabled == true && output.internal_alb_scheme == true
    error_message = "Internal ALB must be internal (private subnets)."
  }
  assert {
    condition     = output.public_alb_enabled == false && output.edge_enabled == false
    error_message = "Internal ALB profile must not expose a public ALB or edge API."
  }
  assert {
    condition     = output.alb_access_logs_enabled == true && output.internal_listener_rule_count == 8
    error_message = "Internal ALB must enable access logs and one path rule per service (+ health rule)."
  }
  assert {
    condition     = output.ingress_service_path_prefixes["catalog"] == "/v1/products" && output.ingress_service_path_prefixes["order"] == "/v1/orders" && output.ingress_service_path_prefixes["payment"] == "/v1/payments"
    error_message = "ALB path rules must match the real service controller prefixes, not an unstripped /api/<service> prefix."
  }
  assert {
    condition     = output.runtime_service_count == 8 && output.target_group_count == 8
    error_message = "Runtime must wire 8 ECS services to 8 target groups."
  }
  assert {
    condition     = output.runtime_autoscaling_target_count == 8 && output.runtime_target_tracking_policy_count == 8 && output.runtime_step_scaling_policy_count == 8
    error_message = "All 8 services must have CPU target tracking and ALB request step scaling."
  }
  assert {
    condition     = output.runtime_alb_request_alarm_count == 8 && output.observability_alarm_count == 43
    error_message = "ALB request alarms (8) plus observability alarms (8 log + 8 5xx + 8 unhealthy + 8 CPU + 8 memory + RDS CPU/storage + DynamoDB = 43) must be planned."
  }
  assert {
    condition     = output.observability_dashboard_name == "tf-aws-dev-runtime"
    error_message = "Observability dashboard must be planned."
  }
}

run "runtime_public_alb_minimal_profile_is_tls13_and_redirects" {
  command = plan
  variables {
    enable_runtime             = true
    enable_internal_alb        = true
    enable_public_alb          = true
    public_alb_certificate_arn = "arn:aws:acm:us-east-1:111122223333:certificate/11111111-2222-3333-4444-555555555555"
    kafka_bootstrap_servers    = "bootstrap.example:9092"
    oauth_issuer_uri           = "https://keycloak.example/realms/ecommerce"
  }
  assert {
    condition     = output.public_alb_enabled == true && output.public_alb_scheme == false
    error_message = "Public ALB must be internet-facing when explicitly enabled."
  }
  assert {
    condition     = output.public_alb_tls_policy == "ELBSecurityPolicy-TLS13-1-2-2021-06"
    error_message = "Public ALB HTTPS listener must use TLS 1.3/1.2 policy."
  }
  assert {
    condition     = output.public_listener_rule_count == 8 && output.internal_listener_rule_count == 8
    error_message = "Both internal and public ALB listeners must route the 8 service paths."
  }
  assert {
    condition     = output.edge_enabled == false && output.runtime_service_count == 8
    error_message = "Public ALB minimal profile must not create the full edge API; ECS services remain private."
  }
}

run "runtime_edge_full_profile_jwt_throttle_waf_429_cloudfront" {
  command = plan
  variables {
    enable_runtime            = true
    enable_internal_alb       = true
    enable_edge_full_profile  = true
    enable_cloudfront         = true
    kafka_bootstrap_servers   = "bootstrap.example:9092"
    oauth_issuer_uri          = "https://keycloak.example/realms/ecommerce"
    keycloak_issuer_uri       = "https://keycloak.example/realms/ecommerce"
    keycloak_audience         = "ecommerce-api"
    api_throttle_rate_limit   = 25
    api_throttle_burst_limit  = 50
    waf_rate_limit            = 1000
    waf_evaluation_window_sec = 300
    critical_route_prefix     = "/v1/payments"
    critical_waf_rate_limit   = 150
  }
  assert {
    condition     = output.edge_enabled == true && output.runtime_service_count == 8
    error_message = "Full edge profile must wire API edge over 8 private ECS services."
  }
  assert {
    condition     = output.edge_api_route_key == "ANY /v1/{proxy+}" && output.edge_api_route_authorization_type == "JWT"
    error_message = "API route must require JWT authorization."
  }
  assert {
    condition     = output.edge_jwt_authorizer_type == "JWT"
    error_message = "Keycloak JWT authorizer must be planned."
  }
  assert {
    condition     = output.edge_api_throttle_rate_limit == 25 && output.edge_api_throttle_burst_limit == 50
    error_message = "API stage throttling must match approved variables."
  }
  assert {
    condition     = output.edge_waf_rate_limit == 1000 && output.edge_waf_rate_limit_response_code == 429
    error_message = "WAF rate rule must be planned with explicit 429 custom response."
  }
  assert {
    condition     = output.edge_critical_route_prefix == "/v1/payments" && output.edge_critical_waf_rate_limit == 150
    error_message = "Critical route (payment) must have a tighter WAF rate limit."
  }
  assert {
    condition     = output.edge_cloudfront_enabled == true
    error_message = "Full edge profile must include CloudFront when enable_cloudfront is true."
  }
  assert {
    condition     = output.public_alb_enabled == false && output.internal_alb_enabled == true
    error_message = "Full edge profile must use the internal ALB behind VPC link, not a public ALB."
  }
}

