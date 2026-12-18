# Consul service intentions for the optional Connect mesh lab.
# Default deny; only the synthetic order probe source may call ecom-probe.
Kind = "service-intentions"
Name = "ecom-probe"

Sources = [
  {
    Name   = "ecom-order"
    Action = "allow"
  },
  {
    Name   = "*"
    Action = "deny"
  }
]
