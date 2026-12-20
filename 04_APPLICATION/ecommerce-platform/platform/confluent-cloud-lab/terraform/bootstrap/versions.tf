terraform {
  required_version = ">= 1.6.0"

  required_providers {
    confluent = {
      source  = "confluentinc/confluent"
      version = "= 2.97.0"
    }
  }
}

# Provider credentials are read only from environment variables injected at
# approved runtime (for example from Vault reference 43). No credential value
# is stored in this repository, a tfvars file, a plan, or committed state.
provider "confluent" {}
