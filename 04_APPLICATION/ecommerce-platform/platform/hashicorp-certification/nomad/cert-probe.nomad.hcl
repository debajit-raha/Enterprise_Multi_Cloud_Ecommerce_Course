# Reference 59 Nomad comparison-only synthetic probe job for certification drills.
# Not the primary runtime; ECS Fargate remains primary and any adoption needs a new ADR.
job "ecom-cert-probe" {
  datacenters = ["dc1"]
  type        = "service"

  group "probe" {
    count = 1

    network {
      port "http" {
        to = 8080
      }
    }

    task "probe" {
      driver = "docker"

      config {
        image   = "python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c"
        command = "python3"
        args    = ["-m", "http.server", "8080"]
        ports   = ["http"]
      }

      resources {
        cpu    = 100
        memory = 128
      }
    }
  }
}
