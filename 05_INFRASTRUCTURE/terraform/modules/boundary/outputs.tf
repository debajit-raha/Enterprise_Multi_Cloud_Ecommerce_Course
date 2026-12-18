output "security_group_id" {
  description = "Boundary security group ID (private-only ingress rules)."
  value       = aws_security_group.boundary.id
}

output "controller_instance_ids" {
  description = "Boundary controller EC2 instance IDs."
  value       = aws_instance.controller[*].id
}

output "worker_instance_ids" {
  description = "Boundary worker EC2 instance IDs."
  value       = aws_instance.worker[*].id
}

output "controller_count" {
  description = "Number of planned Boundary controllers."
  value       = var.controller_count
}

output "worker_count" {
  description = "Number of planned Boundary workers."
  value       = var.worker_count
}

output "instance_profile_name" {
  description = "SSM-managed EC2 instance profile name for Boundary instances."
  value       = aws_iam_instance_profile.boundary.name
}

output "approved_boundary_version" {
  description = "Approved Boundary binary version expected in the Packer-built AMI."
  value       = var.approved_boundary_version
}

output "vault_addr" {
  description = "Approved HTTPS Vault address used for credential brokering."
  value       = var.vault_addr
}

output "vault_role" {
  description = "Approved Vault role name used for credential brokering."
  value       = var.vault_role
}

output "credential_broker_mode" {
  description = "Boundary credential brokering uses Vault via runtime environment token, never embedded secret."
  value       = "vault-env-token-not-embedded"
}

output "application_auth_replaced" {
  description = "Boundary is operator access only and never replaces OIDC/JWT application authentication."
  value       = false
}

output "vault_broker_contract_id" {
  description = "Terraform data contract ID for Vault broker guardrails."
  value       = terraform_data.vault_broker_contract.id
}
