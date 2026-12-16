# Policy for order-service local Vault lab. No wildcard access to other services.
path "secret/data/order-service/*" {
  capabilities = ["read"]
}
path "database/creds/order-service-app" {
  capabilities = ["read"]
}
path "database/creds/order-service-read" {
  capabilities = ["read"]
}
