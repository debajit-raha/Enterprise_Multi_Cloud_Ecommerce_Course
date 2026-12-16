# ecs-runtime Terraform module (reference 49 documentation)

## Purpose
ECS Fargate cluster, Cloud Map services, task definitions with logs/secrets/internal URLs, private ECS services with circuit breaker, CPU target tracking and ALB request step scaling.

## Requirements
- Terraform >= 1.10.0 and AWS provider ~> 6.0 (provider pinned by environment lockfile).
- Standard module contract: `main.tf`, `variables.tf`, `outputs.tf`, `versions.tf`, `README.md`.
- Common tags passed by the root (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`).

## Inputs (summary)
name_prefix, aws_region, vpc_id, private_subnet_ids, ecs_service_security_group_id, service_names, service_port, repository_urls, default_image_tag, image_tags, image_overrides, execution_role_arn, task_role_arns, log_group_names, target_group_arns/suffixes, attach_load_balancer, alb_arn_suffix, service_discovery_namespace, container_insights, enable_execute_command, desired counts, task CPU/memory, autoscaling min/max/targets, kafka_bootstrap_servers, oauth_issuer_uri, RDS/DynamoDB/S3/secret ARNs, OTel/Vault/Consul references, extra env/secrets maps, tags.

## Outputs (summary)
cluster/namespace/service/task definition/service discovery ARNs/names, service count, desired counts, assign_public_ip=false, circuit breaker rollback=true, autoscaling/policy/alarm counts, service_internal_urls, keycloak_token_uri.

## Security and cost notes
ECS tasks in private subnets with assign_public_ip=false; image tags/overrides explicit; secrets injected via ECS secrets; internal service URLs use Cloud Map ecom.internal; circuit breaker rollback enabled; no static credentials; precondition requires Kafka/OAuth inputs.
- No cloud apply is performed by module documentation/tests; environment root gates cost-bearing resources.
- This README is a structural contract; authoritative variable types/defaults are in `variables.tf` and outputs in `outputs.tf`.

## Usage
Called from `environments/aws-dev/main.tf` with `source = "../../modules/ecs-runtime"`. Run `terraform fmt -check -recursive`, `terraform validate`, `terraform test` (mock provider) and reference 49 policy checks from the environment/root scripts. Do not copy-paste provider credentials or real `terraform.tfvars` into the module.
