# Isolated local Consul comparison-lab server configuration (reference 58).
# Non-secret discovery/config only; Vault remains the only secret manager.
datacenter = "dc1"
node_name  = "ecom-consul-lab-1"
data_dir   = "/opt/consul"
server     = true
bootstrap_expect = 1
bind_addr  = "127.0.0.1"
client_addr = "127.0.0.1"
enable_local_script_checks = false

ui_config {
  enabled = false
}

ports {
  http     = 8500
  dns      = 8600
  grpc     = -1
  grpc_tls = -1
}

acl {
  enabled        = true
  default_policy = "deny"
}

# Optional Connect mesh/mTLS configuration lab; runtime certificate/health
# verification must be executed on an approved local/agent runtime before claims.
connect {
  enabled = true
}

telemetry {
  disable_hostname = true
}
