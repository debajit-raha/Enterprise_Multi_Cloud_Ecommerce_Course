# Policy for payment-service local Vault lab. KV read only; no database credential paths.
path "secret/data/payment-service/*" {
  capabilities = ["read"]
}
