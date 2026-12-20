terraform {
  required_version = ">= 1.6.0"

  required_providers {
    confluent = {
      source  = "confluentinc/confluent"
      version = "= 2.97.0"
    }
  }
}

# Credentials are read only from environment variables injected at approved
# runtime from Vault reference 43 or the approved secret manager:
# CONFLUENT_CLOUD_API_KEY / CONFLUENT_CLOUD_API_SECRET,
# KAFKA_ID / KAFKA_REST_ENDPOINT / KAFKA_API_KEY / KAFKA_API_SECRET,
# SCHEMA_REGISTRY_ID / SCHEMA_REGISTRY_REST_ENDPOINT /
# SCHEMA_REGISTRY_API_KEY / SCHEMA_REGISTRY_API_SECRET.
# No credential value is stored in this directory, tfvars, plan or committed state.
provider "confluent" {}
