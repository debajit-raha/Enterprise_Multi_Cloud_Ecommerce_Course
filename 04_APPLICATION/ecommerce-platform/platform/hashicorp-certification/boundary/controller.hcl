# Reference 59 Boundary certification drill controller (candidate static config).
# Boundary is advanced operator access ONLY and never application OIDC/JWT authentication.
# Runtime database URL, KMS root key and Vault references come from approved runtime secrets.
disable_mlock = true

listener "tcp" {
  address     = "127.0.0.1:9210"
  purpose     = "api"
  tls_disable = true
}

controller {
  name        = "ecom-cert-boundary-controller"
  description = "Isolated reference 59 operator-access certification drill controller"

  database {
    url = "env://BOUNDARY_DATABASE_URL"
  }
}

vault {
  address = "https://vault.ecom.internal:8200"
  token   = "env://BOUNDARY_VAULT_TOKEN"
}

# Loopback TLS is disabled only for this local teaching drill. KMS/worker auth
# material is runtime-provided; verify official Boundary version/config syntax
# before any approved lab execution.
