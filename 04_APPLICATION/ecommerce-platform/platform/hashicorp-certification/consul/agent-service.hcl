# Non-secret service registration + HTTP readiness check for reference 59 drills.
service {
  name    = "ecom-cert-probe"
  port    = 8089
  tags    = ["cert-drill", "synthetic", "non-secret"]
  address = "127.0.0.1"

  check {
    id       = "ecom-cert-probe-ready"
    name     = "ecom-cert-probe /health/ready"
    http     = "http://127.0.0.1:8089/health/ready"
    interval = "10s"
    timeout  = "2s"
  }
}
