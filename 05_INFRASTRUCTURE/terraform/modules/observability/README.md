# observability Terraform module (reference 49 documentation)

## Purpose
CloudWatch observability module: SNS alarms topic, optional email subscription, per-service ERROR log metric filters, 43/27 alarms and runtime dashboard for ECS/ALB/RDS/DynamoDB/logs.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_region, kms_key_arn, service_names, log_group_names, ecs_cluster_name, alb_arn_suffix, enable_alb_alarms, target_group_arn_suffixes, rds_instance_id, dynamodb_table_name, alarm_email, enable_alarms/dashboard/log filters, thresholds, tags.

## Outputs (summary)
sns_topic_arn, alarm_count, alarm_breakdown, alarm_names, log_metric_filter_count, dashboard_name, dashboard_arn, otel_trace_env_hint.

## Security and cost notes
SNS topic KMS-encrypted; email subscription only when alarm_email supplied; alarms use service/ALB/RDS/DynamoDB dimensions; no secrets/PII in alarm names/annotations; X-Ray/ELK requires separate approved collector/backend.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/observability"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
