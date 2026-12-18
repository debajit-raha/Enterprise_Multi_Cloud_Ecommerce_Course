output "security_group_id" {
  description = "Nomad security group ID (private-only ingress rules)."
  value       = aws_security_group.nomad.id
}

output "server_instance_ids" {
  description = "Nomad server EC2 instance IDs."
  value       = aws_instance.server[*].id
}

output "client_instance_ids" {
  description = "Nomad client EC2 instance IDs."
  value       = aws_instance.client[*].id
}

output "server_count" {
  description = "Number of planned Nomad servers."
  value       = var.server_count
}

output "client_count" {
  description = "Number of planned Nomad clients."
  value       = var.client_count
}

output "instance_profile_name" {
  description = "SSM-managed EC2 instance profile name for Nomad instances."
  value       = aws_iam_instance_profile.nomad.name
}

output "approved_nomad_version" {
  description = "Approved Nomad binary version expected in the Packer-built AMI."
  value       = var.approved_nomad_version
}

output "primary_runtime" {
  description = "Primary runtime remains ECS Fargate; Nomad never replaces it in this lab."
  value       = var.primary_runtime
}

output "comparison_only" {
  description = "Nomad lab is comparison-only."
  value       = var.comparison_only
}

output "comparison_contract_id" {
  description = "Terraform data contract ID for Nomad comparison-only guardrails."
  value       = terraform_data.comparison_contract.id
}
