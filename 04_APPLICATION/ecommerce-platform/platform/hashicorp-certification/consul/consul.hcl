# Reference 59 isolated local Consul certification drill server.
# Non-secret discovery/config only; Vault remains the only secret manager.
datacenter = "dc1"
node_name  = "ecom-cert-consul-1"
data_dir   = "/tmp/ecom-cert-consul"
server     = true
bootstrap_expect = 1
bind_addr  = "127.0.0.1"
client_addr = "127.0.0.1"
enable_local_script_checks = false

ui_config {
  enabled = false
}

ports {
  http     = 8510
  dns      = 8610
  grpc     = -1
  grpc_tls = -1
}

acl {
  enabled        = true
  default_policy = "deny"
}

connect {
  enabled = true
}

telemetry {
  disable_hostname = true
}
