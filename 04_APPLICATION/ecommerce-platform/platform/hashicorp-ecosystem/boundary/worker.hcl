# Isolated Boundary advanced operator-access lab worker (candidate config).
disable_mlock = true

listener "tcp" {
  address     = "127.0.0.1:9202"
  purpose     = "proxy"
  tls_disable = true
}

worker {
  name              = "ecom-boundary-worker-1"
  description       = "Isolated advanced Boundary comparison lab worker"
  public_addr       = "127.0.0.1:9202"
  initial_upstreams = ["127.0.0.1:9200"]
}

vault {
  address = "https://vault.ecom.internal:8200"
  token   = "env://BOUNDARY_VAULT_TOKEN"
}

# Worker auth/KMS material is supplied at runtime from approved secret storage;
# no static tokens or keys are embedded in this file.
