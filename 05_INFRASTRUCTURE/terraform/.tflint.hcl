config {
  format           = "compact"
  call_module_type = "local"
  force            = false
}

# Reference 49 selected policy split:
# - Conftest/Rego policies in policies/ecommerce.rego enforce security controls.
# - TFLint built-in rules run without external plugins for deterministic offline CI.
# Enable the AWS ruleset plugin only after pinning and caching it in your CI image:
# plugin "aws" {
#   enabled = true
#   version = "0.42.0"
#   source  = "github.com/terraform-linters/tflint-ruleset-aws"
# }
