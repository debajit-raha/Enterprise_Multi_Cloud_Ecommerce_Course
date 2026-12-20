# Disposable approval-gated lab control plane. Every cloud action remains
# NOT EXECUTED by this package. The approved operator must supply non-secret
# selection variables and Vault-injected provider credentials at apply time.

resource "confluent_environment" "lab" {
  display_name = var.environment_name

  stream_governance {
    package = var.stream_governance_package
  }

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_kafka_cluster" "primary" {
  display_name = var.cluster_name
  availability = var.availability
  cloud        = var.cloud
  region       = var.region

  dynamic "basic" {
    for_each = var.cluster_tier == "basic" ? [1] : []
    content {}
  }

  dynamic "standard" {
    for_each = var.cluster_tier == "standard" ? [1] : []
    content {}
  }

  dynamic "dedicated" {
    for_each = var.cluster_tier == "dedicated" ? [1] : []
    content {
      cku = var.dedicated_cku
    }
  }

  dynamic "enterprise" {
    for_each = var.cluster_tier == "enterprise" ? [1] : []
    content {}
  }

  environment {
    id = confluent_environment.lab.id
  }

  lifecycle {
    prevent_destroy = false
  }
}

locals {
  private_link_enabled = var.enable_private_networking && var.private_network_mode == "privatelink"
  peering_enabled      = var.enable_private_networking && var.private_network_mode == "peering"
  private_network_any  = local.private_link_enabled || local.peering_enabled
}

resource "confluent_network" "private" {
  count = local.private_network_any ? 1 : 0

  display_name     = var.private_network_display_name
  cloud            = var.cloud
  region           = var.region
  connection_types = local.private_link_enabled ? ["PRIVATELINK"] : ["PEERING"]
  zones            = var.private_network_zones
  cidr             = local.peering_enabled ? var.private_network_cidr : null

  environment {
    id = confluent_environment.lab.id
  }

  lifecycle {
    prevent_destroy = false

    precondition {
      condition     = !local.private_network_any || length(var.private_network_zones) > 0
      error_message = "private_network_zones must be approved and supplied when private networking is enabled."
    }

    precondition {
      condition     = !local.peering_enabled || length(var.private_network_cidr) > 0
      error_message = "private_network_cidr must be approved and supplied when peering is enabled."
    }
  }
}

resource "confluent_private_link_attachment" "lab" {
  count = local.private_link_enabled ? 1 : 0

  display_name = var.private_link_display_name
  cloud        = var.cloud
  region       = var.region

  environment {
    id = confluent_environment.lab.id
  }

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_peering" "lab" {
  count = local.peering_enabled ? 1 : 0

  display_name = var.peering_display_name

  aws {
    account         = var.peering_customer_account
    vpc             = var.peering_customer_vpc
    routes          = var.peering_customer_routes
    customer_region = var.peering_customer_region
  }

  environment {
    id = confluent_environment.lab.id
  }

  network {
    id = confluent_network.private[0].id
  }

  lifecycle {
    prevent_destroy = false

    precondition {
      condition = !local.peering_enabled || (
        var.cloud == "AWS" &&
        length(var.peering_customer_account) > 0 &&
        length(var.peering_customer_vpc) > 0 &&
        length(var.peering_customer_routes) > 0 &&
        length(var.peering_customer_region) > 0
      )
      error_message = "Current reference 62 peering template implements the AWS VPC peering path only. When peering is enabled, var.cloud must be AWS and all approved AWS peering inputs must be supplied. Azure VNet peering or GCP VPC peering require a separately reviewed template and approval."
    }
  }
}
