# Reference 59 Boundary certification drill worker (candidate static config).
disable_mlock = true

listener "tcp" {
  address     = "127.0.0.1:9212"
  purpose     = "proxy"
  tls_disable = true
}

worker {
  name              = "ecom-cert-boundary-worker-1"
  description       = "Isolated reference 59 operator-access certification drill worker"
  public_addr       = "127.0.0.1:9212"
  initial_upstreams = ["127.0.0.1:9210"]
}

vault {
  address = "https://vault.ecom.internal:8200"
  token   = "env://BOUNDARY_VAULT_TOKEN"
}

# Worker auth/KMS material is supplied at runtime from approved secret storage;
# no static tokens or keys are embedded in this file.
