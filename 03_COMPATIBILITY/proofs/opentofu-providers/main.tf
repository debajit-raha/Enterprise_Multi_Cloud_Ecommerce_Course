terraform {
  required_version = ">= 1.17.3"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 6.75.0"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "= 5.16.0"
    }
    google = {
      source  = "hashicorp/google"
      version = "= 8.12.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

provider "azurerm" {
  features {}
}

provider "google" {
  project = "proof-no-cloud-project"
  region  = "us-central1"
}
