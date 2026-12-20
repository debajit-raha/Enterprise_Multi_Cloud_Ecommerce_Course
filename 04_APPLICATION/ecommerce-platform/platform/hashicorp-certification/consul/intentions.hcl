# Consul service intentions for the optional Connect/mesh certification drill.
# Default deny; only the synthetic order probe source may call ecom-cert-probe.
Kind = "service-intentions"
Name = "ecom-cert-probe"

Sources = [
  {
    Name   = "ecom-cert-order"
    Action = "allow"
  },
  {
    Name   = "*"
    Action = "deny"
  }
]
