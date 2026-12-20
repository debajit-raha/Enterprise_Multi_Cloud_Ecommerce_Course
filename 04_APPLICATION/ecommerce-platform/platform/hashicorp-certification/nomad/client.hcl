# Reference 59 Nomad comparison-only certification client configuration.
datacenter = "dc1"
data_dir   = "/tmp/ecom-cert-nomad-client"
name       = "ecom-cert-nomad-client-1"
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
