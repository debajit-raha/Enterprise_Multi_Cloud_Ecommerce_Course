module "kms" {
  source         = "../../modules/kms"
  name_prefix    = local.name_prefix
  aws_account_id = var.aws_account_id
  aws_region     = var.aws_region
  tags           = local.common_tags
}

module "network" {
  source                     = "../../modules/network"
  name_prefix                = local.name_prefix
  aws_account_id             = var.aws_account_id
  aws_region                 = var.aws_region
  vpc_cidr                   = var.vpc_cidr
  availability_zones         = var.availability_zones
  public_subnet_cidrs        = var.public_subnet_cidrs
  private_subnet_cidrs       = var.private_subnet_cidrs
  enable_nat_gateway         = var.enable_nat_gateway
  single_nat_gateway         = var.single_nat_gateway
  enable_interface_endpoints = var.enable_interface_endpoints
  enable_flow_logs           = var.enable_flow_logs
  flow_logs_retention_days   = var.flow_logs_retention_days
  flow_logs_kms_key_arn      = module.kms.key_arn
  tags                       = local.common_tags
}

module "security_groups" {
  source                    = "../../modules/security-groups"
  name_prefix               = local.name_prefix
  vpc_id                    = module.network.vpc_id
  vpc_cidr                  = module.network.vpc_cidr
  alb_https_ingress_cidrs   = var.alb_https_ingress_cidrs
  alb_http_redirect_enabled = var.alb_http_redirect_enabled
  service_port              = var.service_port
  tags                      = local.common_tags
}

module "ecr" {
  source          = "../../modules/ecr"
  name_prefix     = local.name_prefix
  service_names   = var.service_names
  kms_key_arn     = module.kms.key_arn
  max_image_count = var.ecr_max_image_count
  tags            = local.common_tags
}

module "dynamodb" {
  source                         = "../../modules/dynamodb"
  name_prefix                    = local.name_prefix
  table_suffix                   = var.dynamodb_table_suffix
  kms_key_arn                    = module.kms.key_arn
  point_in_time_recovery_enabled = var.dynamodb_point_in_time_recovery_enabled
  deletion_protection_enabled    = var.dynamodb_deletion_protection_enabled
  stream_enabled                 = var.dynamodb_stream_enabled
  tags                           = local.common_tags
}

module "rds" {
  source                  = "../../modules/rds-postgres"
  name_prefix             = local.name_prefix
  subnet_ids              = module.network.private_subnet_ids
  security_group_ids      = [module.security_groups.rds_security_group_id]
  kms_key_arn             = module.kms.key_arn
  instance_class          = var.rds_instance_class
  allocated_storage       = var.rds_allocated_storage
  engine_version          = var.rds_engine_version
  db_name                 = var.rds_db_name
  multi_az                = var.rds_multi_az
  backup_retention_period = var.rds_backup_retention_period
  deletion_protection     = var.rds_deletion_protection
  skip_final_snapshot     = var.rds_skip_final_snapshot
  tags                    = local.common_tags
}

module "s3" {
  source         = "../../modules/s3"
  name_prefix    = local.name_prefix
  aws_account_id = var.aws_account_id
  kms_key_arn    = module.kms.key_arn
  buckets        = var.buckets
  tags           = local.common_tags
}

module "logs" {
  source          = "../../modules/logs"
  name_prefix     = local.name_prefix
  log_group_names = var.service_names
  retention_days  = var.log_retention_days
  kms_key_arn     = module.kms.key_arn
  tags            = local.common_tags
}

module "secrets" {
  source                  = "../../modules/secrets"
  name_prefix             = local.name_prefix
  secret_names            = var.placeholder_secret_names
  kms_key_arn             = module.kms.key_arn
  recovery_window_in_days = 7
  tags                    = local.common_tags
}

module "iam" {
  source                          = "../../modules/iam"
  name_prefix                     = local.name_prefix
  service_names                   = var.service_names
  ecr_repository_arns             = module.ecr.repository_arns
  log_group_arns                  = module.logs.log_group_arns
  kms_key_arn                     = module.kms.key_arn
  dynamodb_table_arn              = module.dynamodb.table_arn
  db_secret_arn                   = module.rds.master_user_secret_arn
  invoice_bucket_arn              = module.s3.bucket_arns["invoice-documents"]
  audit_bucket_arn                = module.s3.bucket_arns["audit-archive"]
  payment_webhook_secret_arn      = module.secrets.secret_arns["payment-webhook-secret"]
  notification_receipt_secret_arn = module.secrets.secret_arns["notification-receipt-secret"]
  tags                            = local.common_tags
}

# ---------------------------------------------------------------------------
# Reference 46: runtime / ingress / edge / observability (all opt-in)
# ---------------------------------------------------------------------------
module "ingress" {
  count = var.enable_runtime ? 1 : 0

  source                         = "../../modules/ingress"
  name_prefix                    = local.name_prefix
  aws_account_id                 = var.aws_account_id
  aws_region                     = var.aws_region
  vpc_id                         = module.network.vpc_id
  public_subnet_ids              = module.network.public_subnet_ids
  private_subnet_ids             = module.network.private_subnet_ids
  alb_security_group_id          = module.security_groups.alb_security_group_id
  internal_alb_security_group_id = module.security_groups.internal_alb_security_group_id
  kms_key_arn                    = module.kms.key_arn
  service_names                  = var.service_names
  service_port                   = var.service_port
  enable_internal_alb            = var.enable_internal_alb
  enable_public_alb              = var.enable_public_alb
  public_certificate_arn         = var.public_alb_certificate_arn
  enable_alb_access_logs         = true
  enable_deletion_protection     = false
  tags                           = local.common_tags
}

module "ecs_runtime" {
  count = var.enable_runtime ? 1 : 0

  source                             = "../../modules/ecs-runtime"
  name_prefix                        = local.name_prefix
  aws_region                         = var.aws_region
  vpc_id                             = module.network.vpc_id
  private_subnet_ids                 = module.network.private_subnet_ids
  ecs_service_security_group_id      = module.security_groups.ecs_service_security_group_id
  service_names                      = var.service_names
  service_port                       = var.service_port
  repository_urls                    = module.ecr.repository_urls
  default_image_tag                  = var.runtime_default_image_tag
  image_tags                         = var.runtime_image_tags
  image_overrides                    = var.runtime_image_overrides
  execution_role_arn                 = module.iam.execution_role_arn
  task_role_arns                     = module.iam.task_role_arns
  log_group_names                    = module.logs.log_group_names
  target_group_arns                  = try(one(module.ingress[*].target_group_arns), {})
  target_group_arn_suffixes          = try(one(module.ingress[*].target_group_arn_suffixes), {})
  attach_load_balancer               = local.runtime_attach_load_balancer
  alb_arn_suffix                     = local.runtime_alb_arn_suffix
  default_desired_count              = var.runtime_default_desired_count
  desired_counts                     = var.runtime_desired_counts
  task_cpu                           = var.runtime_task_cpu
  task_memory                        = var.runtime_task_memory
  enable_autoscaling                 = var.runtime_enable_autoscaling
  min_capacity                       = var.runtime_min_capacity
  max_capacity                       = var.runtime_max_capacity
  cpu_target_value                   = var.runtime_cpu_target_value
  alb_request_step_threshold         = var.runtime_alb_request_step_threshold
  kafka_bootstrap_servers            = var.kafka_bootstrap_servers
  oauth_issuer_uri                   = var.oauth_issuer_uri
  rds_endpoint                       = module.rds.db_endpoint
  rds_port                           = module.rds.db_port
  rds_db_name                        = var.rds_db_name
  service_database_names             = var.service_database_names
  rds_master_secret_arn              = module.rds.master_user_secret_arn
  dynamodb_table_name                = module.dynamodb.table_name
  invoice_bucket_name                = module.s3.bucket_names["invoice-documents"]
  audit_bucket_name                  = module.s3.bucket_names["audit-archive"]
  payment_webhook_secret_arn         = module.secrets.secret_arns["payment-webhook-secret"]
  notification_receipt_secret_arn    = module.secrets.secret_arns["notification-receipt-secret"]
  otel_exporter_otlp_traces_endpoint = var.otel_exporter_otlp_traces_endpoint
  vault_addr                         = var.vault_addr
  consul_http_addr                   = var.consul_http_addr
  extra_service_environment          = var.runtime_extra_service_environment
  extra_service_secrets              = var.runtime_extra_service_secrets
  tags                               = local.common_tags
}

module "edge" {
  count = var.enable_runtime && var.enable_edge_full_profile ? 1 : 0

  source                      = "../../modules/edge"
  name_prefix                 = local.name_prefix
  aws_account_id              = var.aws_account_id
  aws_region                  = var.aws_region
  vpc_id                      = module.network.vpc_id
  vpc_cidr                    = module.network.vpc_cidr
  private_subnet_ids          = module.network.private_subnet_ids
  kms_key_arn                 = module.kms.key_arn
  internal_alb_listener_arn   = try(one(module.ingress[*].internal_alb_listener_arn), "")
  enable_edge                 = true
  enable_cloudfront           = var.enable_cloudfront
  keycloak_issuer_uri         = var.keycloak_issuer_uri
  keycloak_audience           = var.keycloak_audience
  edge_required_scopes        = var.edge_required_scopes
  api_throttle_rate_limit     = var.api_throttle_rate_limit
  api_throttle_burst_limit    = var.api_throttle_burst_limit
  waf_rate_limit              = var.waf_rate_limit
  waf_evaluation_window_sec   = var.waf_evaluation_window_sec
  critical_route_prefix       = var.critical_route_prefix
  critical_waf_rate_limit     = var.critical_waf_rate_limit
  enable_managed_common_rules = var.enable_waf_managed_rules
  tags                        = local.common_tags
}

module "observability" {
  count = var.enable_runtime ? 1 : 0

  source                    = "../../modules/observability"
  name_prefix               = local.name_prefix
  aws_region                = var.aws_region
  kms_key_arn               = module.kms.key_arn
  service_names             = var.service_names
  log_group_names           = module.logs.log_group_names
  ecs_cluster_name          = try(one(module.ecs_runtime[*].cluster_name), "")
  alb_arn_suffix            = local.runtime_alb_arn_suffix
  enable_alb_alarms         = local.runtime_any_alb_enabled
  target_group_arn_suffixes = try(one(module.ingress[*].target_group_arn_suffixes), {})
  rds_instance_id           = module.rds.db_instance_id
  dynamodb_table_name       = module.dynamodb.table_name
  alarm_email               = var.alarm_email
  enable_alarms             = var.enable_observability_alarms
  enable_dashboard          = var.enable_observability_dashboard
  tags                      = local.common_tags
}

check "runtime_required_inputs" {
  assert {
    condition     = !var.enable_runtime || (var.kafka_bootstrap_servers != "" && var.oauth_issuer_uri != "")
    error_message = "enable_runtime=true requires kafka_bootstrap_servers and oauth_issuer_uri (no localhost placeholder in ECS)."
  }
  assert {
    condition     = !var.enable_edge_full_profile || (var.enable_runtime && var.enable_internal_alb && var.keycloak_issuer_uri != "")
    error_message = "enable_edge_full_profile requires enable_runtime=true, enable_internal_alb=true and keycloak_issuer_uri."
  }
}
