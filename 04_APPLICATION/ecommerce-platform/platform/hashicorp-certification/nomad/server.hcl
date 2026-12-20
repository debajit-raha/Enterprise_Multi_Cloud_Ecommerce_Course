# Reference 59 Nomad comparison-only certification server configuration.
# ECS Fargate remains the primary platform runtime; Nomad is not the primary runtime.
datacenter = "dc1"
data_dir   = "/tmp/ecom-cert-nomad-server"
name       = "ecom-cert-nomad-server-1"
bind_addr  = "127.0.0.1"

server {
  enabled          = true
  bootstrap_expect = 1
}

acl {
  enabled = true
}

telemetry {
  disable_hostname = true
}

# ACL bootstrap tokens and TLS material are runtime-provided and never embedded here.
