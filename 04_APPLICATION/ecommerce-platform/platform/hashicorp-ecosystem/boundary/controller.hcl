# Isolated Boundary advanced operator-access lab controller (candidate config).
# Boundary is not application authentication and never replaces OIDC/JWT.
# Runtime secrets come from environment/approved secret manager, never literals.
disable_mlock = true

listener "tcp" {
  address     = "127.0.0.1:9200"
  purpose     = "api"
  tls_disable = true
}

controller {
  name        = "ecom-boundary-controller"
  description = "Isolated advanced Boundary comparison lab controller"

  database {
    url = "env://BOUNDARY_DATABASE_URL"
  }
}

vault {
  address = "https://vault.ecom.internal:8200"
  token   = "env://BOUNDARY_VAULT_TOKEN"
}

# The KMS root key and worker auth secrets are runtime-provided and must not be
# committed here; verify exact Boundary version/syntax before an approved lab.
