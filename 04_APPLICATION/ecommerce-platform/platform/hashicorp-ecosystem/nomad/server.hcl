# Nomad comparison-only lab server configuration (reference 58).
# ECS Fargate remains the primary platform runtime; Nomad is not the primary runtime.
datacenter = "dc1"
data_dir   = "/opt/nomad"
name       = "ecom-nomad-lab-server-1"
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

# ACL bootstrap token/TLS keys are runtime-provided and never embedded here.
