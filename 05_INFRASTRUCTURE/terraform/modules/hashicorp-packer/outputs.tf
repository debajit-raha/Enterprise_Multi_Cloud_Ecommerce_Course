output "ami_id" {
  description = "Packer-built immutable AMI ID passed to EC2-hosted platform modules."
  value       = var.ami_id
}

output "source_ami_id" {
  description = "Pinned source AMI ID before Packer hardening."
  value       = var.source_ami_id
}

output "image_contract_id" {
  description = "Terraform data contract ID capturing pinned plugin/checksum/tags/scan requirements."
  value       = terraform_data.image_contract.id
}

output "builder_role_arn" {
  description = "IAM role ARN assumed by the Packer builder instance."
  value       = aws_iam_role.packer_builder.arn
}

output "builder_instance_profile_name" {
  description = "Instance profile name for the Packer builder."
  value       = aws_iam_instance_profile.packer_builder.name
}

output "packer_plugin_version" {
  description = "Exact pinned Packer amazon plugin version."
  value       = var.packer_plugin_version
}

output "base_image_checksum" {
  description = "Pinned base image/artifact checksum."
  value       = var.base_image_checksum
}

output "scan_result" {
  description = "Approved scan result required to be PASS."
  value       = var.scan_result
}

output "target_workload" {
  description = "Packer target workload; EC2 only."
  value       = var.target_workload
}

output "fargate_image_build_allowed" {
  description = "ECS Fargate container images must not be built with Packer."
  value       = false
}

output "image_tags" {
  description = "Tags applied to the AMI resource."
  value       = merge(var.tags, var.image_tags)
}
