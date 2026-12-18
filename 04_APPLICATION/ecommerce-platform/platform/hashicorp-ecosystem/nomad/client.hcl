# Nomad comparison-only lab client configuration (reference 58).
datacenter = "dc1"
data_dir   = "/opt/nomad"
name       = "ecom-nomad-lab-client-1"
bind_addr  = "127.0.0.1"

client {
  enabled = true
}

acl {
  enabled = true
}

telemetry {
  disable_hostname = true
}

# Runtime secrets/ACL tokens are supplied from approved secret storage; none are embedded.
