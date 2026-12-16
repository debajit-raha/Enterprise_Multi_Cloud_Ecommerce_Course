terraform {
  backend "s3" {
    encrypt      = true
    use_lockfile = true
    key          = "env/aws-dev/terraform.tfstate"
  }
}
