terraform {
  backend "gcs" {
    prefix = "env/gcp-dev/terraform.tfstate"
  }
}
