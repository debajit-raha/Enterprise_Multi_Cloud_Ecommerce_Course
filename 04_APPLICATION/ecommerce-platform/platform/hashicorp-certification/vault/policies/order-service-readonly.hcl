# Reference 59 certification drill policy — order-service least privilege.
# Local dev lab only. No wildcard admin and no payment-service path.
path "secret/data/ecom/cert/order/config" {
  capabilities = ["read"]
}

path "secret/metadata/ecom/cert/order/config" {
  capabilities = ["read", "list"]
}

path "database/creds/cert-order-readonly" {
  capabilities = ["read"]
}

path "secret/data/ecom/cert/payment/*" {
  capabilities = ["deny"]
}
