output "security_group_id" {
  description = "Consul security group ID (private-only ingress rules)."
  value       = aws_security_group.consul.id
}

output "instance_ids" {
  description = "Consul server EC2 instance IDs."
  value       = aws_instance.consul[*].id
}

output "private_ips" {
  description = "Private IP addresses of Consul servers."
  value       = aws_instance.consul[*].private_ip
}

output "instance_profile_name" {
  description = "SSM-managed EC2 instance profile name for the Consul servers."
  value       = aws_iam_instance_profile.consul.name
}

output "server_count" {
  description = "Number of planned Consul servers."
  value       = var.server_count
}

output "approved_consul_version" {
  description = "Approved Consul binary version expected in the Packer-built AMI."
  value       = var.approved_consul_version
}

output "connect_enabled" {
  description = "Whether optional Consul Connect mesh configuration is enabled."
  value       = var.enable_connect
}

output "mesh_mtls_mode" {
  description = "Candidate mesh/mTLS mode; runtime verification required before any production claim."
  value       = var.enable_connect ? "consul-connect-auto-encrypt-verify-in-lab" : "disabled"
}

output "non_secret_kv_allowed" {
  description = "Policy reminder: Consul KV is for non-secret discovery/config only; Vault owns secrets."
  value       = true
}

output "listener_ports" {
  description = "Private Consul listener ports allowed from approved CIDRs."
  value       = { server_rpc = 8300, serf_lan_tcp = 8301, serf_wan = 8302, http_api = 8500, dns = 8600 }
}
