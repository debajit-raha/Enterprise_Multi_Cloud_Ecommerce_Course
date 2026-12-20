# Reference 59 certification drill policy — payment-service isolation.
# Local dev lab only. Dynamic database credentials are short-lived and revocable.
path "secret/data/ecom/cert/payment/config" {
  capabilities = ["read"]
}

path "secret/metadata/ecom/cert/payment/config" {
  capabilities = ["read", "list"]
}

path "database/creds/cert-payment-owner" {
  capabilities = ["read"]
}

path "secret/data/ecom/cert/order/*" {
  capabilities = ["deny"]
}

path "database/creds/cert-order-readonly" {
  capabilities = ["deny"]
}
