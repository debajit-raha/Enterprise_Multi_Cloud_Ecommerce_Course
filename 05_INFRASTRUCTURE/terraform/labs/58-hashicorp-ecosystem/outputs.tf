output "packer_ami_id" {
  description = "Packer-built immutable AMI ID used by EC2-hosted HashiCorp lab modules."
  value       = module.packer.ami_id
}

output "packer_plugin_version" {
  description = "Exact pinned Packer amazon plugin version."
  value       = module.packer.packer_plugin_version
}

output "packer_scan_result" {
  description = "Approved AMI scan result required to be PASS."
  value       = module.packer.scan_result
}

output "packer_fargate_build_allowed" {
  description = "Packer never builds ECS Fargate images."
  value       = module.packer.fargate_image_build_allowed
}

output "consul_server_count" {
  description = "Consul server count in the isolated comparison lab."
  value       = module.consul.server_count
}

output "consul_connect_enabled" {
  description = "Whether optional Consul Connect mesh configuration is enabled."
  value       = module.consul.connect_enabled
}

output "consul_mesh_mtls_mode" {
  description = "Candidate Consul Connect mesh/mTLS mode; runtime verification required."
  value       = module.consul.mesh_mtls_mode
}

output "consul_non_secret_kv_allowed" {
  description = "Consul KV is restricted to non-secret discovery/config; Vault owns secrets."
  value       = module.consul.non_secret_kv_allowed
}

output "boundary_controller_count" {
  description = "Boundary controller count in the advanced lab."
  value       = module.boundary.controller_count
}

output "boundary_worker_count" {
  description = "Boundary worker count in the advanced lab."
  value       = module.boundary.worker_count
}

output "boundary_credential_broker_mode" {
  description = "Boundary Vault credential broker mode; no secret embedded."
  value       = module.boundary.credential_broker_mode
}

output "boundary_application_auth_replaced" {
  description = "Boundary never replaces application OIDC/JWT authentication."
  value       = module.boundary.application_auth_replaced
}

output "nomad_primary_runtime" {
  description = "Primary runtime remains ECS Fargate; Nomad is comparison-only."
  value       = module.nomad.primary_runtime
}

output "nomad_comparison_only" {
  description = "Nomad comparison-only flag is always true."
  value       = module.nomad.comparison_only
}

output "nomad_server_count" {
  description = "Nomad server count for the comparison lab."
  value       = module.nomad.server_count
}

output "nomad_client_count" {
  description = "Nomad client count for the comparison lab."
  value       = module.nomad.client_count
}

output "common_tags" {
  description = "Common tags passed to every module."
  value       = local.common_tags
}
