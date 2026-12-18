# Non-secret service registration + HTTP health check for the isolated Consul lab.
service {
  name    = "ecom-probe"
  port    = 8080
  tags    = ["lab", "synthetic", "non-secret"]
  address = "127.0.0.1"

  check {
    id       = "ecom-probe-ready"
    name     = "ecom-probe /health/ready"
    http     = "http://127.0.0.1:8080/health/ready"
    interval = "10s"
    timeout  = "2s"
  }
}
