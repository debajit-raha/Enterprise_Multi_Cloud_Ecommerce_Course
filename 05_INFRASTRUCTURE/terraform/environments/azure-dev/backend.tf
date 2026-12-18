terraform {
  backend "azurerm" {
    key              = "env/azure-dev/terraform.tfstate"
    use_azuread_auth = true
    use_oidc         = true
  }
}
