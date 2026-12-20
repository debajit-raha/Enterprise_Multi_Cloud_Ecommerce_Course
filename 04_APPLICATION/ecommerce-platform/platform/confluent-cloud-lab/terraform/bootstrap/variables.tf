variable "environment_name" {
  description = "Display name for the disposable approved Confluent Cloud lab environment."
  type        = string
  default     = "ecom-confluent-cloud-lab-62"
}

variable "cluster_name" {
  description = "Display name for the disposable approved Confluent Cloud lab Kafka cluster."
  type        = string
  default     = "ecom-confluent-cloud-lab-62-kafka"
}

variable "cloud" {
  description = "Approved cloud provider for the lab cluster: AWS, AZURE or GCP. Must be verified at approval time."
  type        = string
  validation {
    condition     = contains(["AWS", "AZURE", "GCP"], var.cloud)
    error_message = "cloud must be one of AWS, AZURE or GCP after approval."
  }
}

variable "region" {
  description = "Approved region for the lab cluster; tier and region availability must be verified from official docs before apply."
  type        = string
}

variable "cluster_tier" {
  description = "Approved cluster tier: basic, standard, dedicated or enterprise."
  type        = string
  validation {
    condition     = contains(["basic", "standard", "dedicated", "enterprise"], var.cluster_tier)
    error_message = "cluster_tier must be basic, standard, dedicated or enterprise."
  }
}

variable "availability" {
  description = "Approved availability mode for the selected tier (for example SINGLE_ZONE, MULTI_ZONE or HIGH per provider/tier docs)."
  type        = string
  validation {
    condition     = contains(["SINGLE_ZONE", "MULTI_ZONE", "HIGH"], var.availability)
    error_message = "availability must be SINGLE_ZONE, MULTI_ZONE or HIGH; confirm it for the chosen tier."
  }
}

variable "dedicated_cku" {
  description = "CKU count used only when cluster_tier is dedicated; verify sizing and cost at approval time."
  type        = number
  default     = 2
}

variable "stream_governance_package" {
  description = "Stream Governance package for the environment: ESSENTIALS or ADVANCED; verify Schema Registry compatibility and subject quotas before apply."
  type        = string
  validation {
    condition     = contains(["ESSENTIALS", "ADVANCED"], var.stream_governance_package)
    error_message = "stream_governance_package must be ESSENTIALS or ADVANCED."
  }
}

variable "enable_private_networking" {
  description = "Explicit approval switch for private networking; false by default and never silently enabled."
  type        = bool
  default     = false
}

variable "private_network_mode" {
  description = "Private networking mode when explicitly approved: disabled, privatelink or peering."
  type        = string
  default     = "disabled"
  validation {
    condition     = contains(["disabled", "privatelink", "peering"], var.private_network_mode)
    error_message = "private_network_mode must be disabled, privatelink or peering."
  }
}

variable "private_network_display_name" {
  description = "Display name for the conditional private network resource."
  type        = string
  default     = "ecom-confluent-cloud-lab-62-network"
}

variable "private_network_zones" {
  description = "Approved zone list for private networking (required only when private networking is enabled; confirm availability)."
  type        = list(string)
  default     = []
}

variable "private_network_cidr" {
  description = "Approved non-overlapping CIDR for the peering network (required only when peering is enabled)."
  type        = string
  default     = ""
}

variable "private_link_display_name" {
  description = "Display name for the conditional PrivateLink attachment."
  type        = string
  default     = "ecom-confluent-cloud-lab-62-privatelink"
}

variable "peering_display_name" {
  description = "Display name for the conditional peering resource."
  type        = string
  default     = "ecom-confluent-cloud-lab-62-peering"
}

variable "peering_customer_account" {
  description = "Approved customer AWS account identifier for peering (supplied only at approved runtime)."
  type        = string
  default     = ""
}

variable "peering_customer_vpc" {
  description = "Approved customer VPC identifier for peering (supplied only at approved runtime)."
  type        = string
  default     = ""
}

variable "peering_customer_routes" {
  description = "Approved customer route CIDRs for peering (supplied only at approved runtime)."
  type        = list(string)
  default     = []
}

variable "peering_customer_region" {
  description = "Approved customer AWS region for peering (supplied only at approved runtime)."
  type        = string
  default     = ""
}
