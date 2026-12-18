variable "environment" {
  description = "Explicit disposable lab environment allowlist; only azure-dev is accepted."
  type        = string
  default     = "azure-dev"

  validation {
    condition     = var.environment == "azure-dev"
    error_message = "Only the explicit disposable environment azure-dev is allowed."
  }
}

variable "subscription_id" {
  description = "Human-approved Azure subscription GUID for the disposable lab."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.subscription_id))
    error_message = "subscription_id must be an Azure GUID approved for this disposable lab."
  }
}

variable "tenant_id" {
  description = "Microsoft Entra tenant GUID used for managed identity and PostgreSQL authentication."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.tenant_id))
    error_message = "tenant_id must be a Microsoft Entra tenant GUID."
  }
}

variable "location" {
  description = "Approved Azure region allowlist for the disposable portability slice."
  type        = string
  default     = "eastus"

  validation {
    condition     = contains(["eastus", "westus2", "westus3", "westeurope", "northeurope"], var.location)
    error_message = "location must be one of the approved lab regions."
  }
}

variable "name_suffix" {
  description = "Lowercase alphanumeric suffix (4-8 characters) for globally unique lab names."
  type        = string

  validation {
    condition     = can(regex("^[a-z0-9]{4,8}$", var.name_suffix))
    error_message = "name_suffix must be 4-8 lowercase alphanumeric characters."
  }
}

variable "owner" {
  description = "Human owner tag for the disposable lab."
  type        = string
  default     = "course-platform"

  validation {
    condition     = length(trimspace(var.owner)) >= 3
    error_message = "owner must identify a responsible owner."
  }
}

variable "project" {
  description = "Project tag prefix."
  type        = string
  default     = "ecommerce-platform"

  validation {
    condition     = length(trimspace(var.project)) >= 3
    error_message = "project must contain at least 3 characters."
  }
}

variable "cost_center" {
  description = "Cost-center tag used by the course budget guard."
  type        = string
  default     = "ecom-course"

  validation {
    condition     = length(trimspace(var.cost_center)) >= 3
    error_message = "cost_center must contain at least 3 characters."
  }
}

variable "data_class" {
  description = "Only synthetic lab data is allowed in this disposable slice."
  type        = string
  default     = "synthetic"

  validation {
    condition     = var.data_class == "synthetic"
    error_message = "data_class must be synthetic; production data is never allowed."
  }
}

variable "expiry" {
  description = "Human-approved teardown date in YYYY-MM-DD format."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", var.expiry))
    error_message = "expiry must be a YYYY-MM-DD date approved for teardown."
  }
}

variable "vnet_cidr" {
  description = "Private /16 address space isolated from AWS 10.20.0.0/16 and CDK 10.52.0.0/16."
  type        = string
  default     = "10.53.0.0/16"

  validation {
    condition     = can(regex("^10\\.[0-9]{1,3}\\.[0-9]{1,3}\\.0/16$", var.vnet_cidr))
    error_message = "vnet_cidr must be a private 10.x /16 network distinct from other cloud tracks."
  }
}

variable "postgres_sku_name" {
  description = "Cost-guarded Azure PostgreSQL Flexible Server SKU."
  type        = string
  default     = "B_Standard_B1ms"

  validation {
    condition     = contains(["B_Standard_B1ms", "B_Standard_B2s"], var.postgres_sku_name)
    error_message = "postgres_sku_name must be an approved burstable lab SKU."
  }
}

variable "postgres_version" {
  description = "Supported PostgreSQL major version."
  type        = string
  default     = "16"

  validation {
    condition     = contains(["15", "16", "17"], var.postgres_version)
    error_message = "postgres_version must be 15, 16 or 17."
  }
}

variable "postgres_storage_mb" {
  description = "Cost-guarded PostgreSQL storage size in MB."
  type        = number
  default     = 32768

  validation {
    condition     = var.postgres_storage_mb >= 32768 && var.postgres_storage_mb <= 131072
    error_message = "postgres_storage_mb must be between 32768 and 131072 for the lab."
  }
}

variable "database_names" {
  description = "Bounded set of service databases in the small catalogue + order read-path slice."
  type        = list(string)
  default     = ["catalog", "orders"]

  validation {
    condition = (
      length(var.database_names) >= 1 &&
      length(var.database_names) <= 8 &&
      length(distinct(var.database_names)) == length(var.database_names) &&
      alltrue([for name in var.database_names : can(regex("^[a-z][a-z0-9_]{2,30}$", name))])
    )
    error_message = "database_names must contain 1-8 unique lowercase PostgreSQL identifiers."
  }
}

variable "postgres_admin_object_id" {
  description = "Entra user/group/principal object GUID granted PostgreSQL AD administrator."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$", var.postgres_admin_object_id))
    error_message = "postgres_admin_object_id must be a GUID."
  }
}

variable "postgres_admin_principal_name" {
  description = "User principal name or group name for the PostgreSQL Entra administrator."
  type        = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.postgres_admin_principal_name))
    error_message = "postgres_admin_principal_name must be a valid user principal name."
  }
}

variable "postgres_admin_principal_type" {
  description = "Entra principal type for the PostgreSQL administrator."
  type        = string
  default     = "User"

  validation {
    condition     = contains(["User", "Group", "ServicePrincipal"], var.postgres_admin_principal_type)
    error_message = "postgres_admin_principal_type must be User, Group or ServicePrincipal."
  }
}

variable "github_oidc_subject" {
  description = "Restricted GitHub Actions OIDC subject for the workload identity federation credential."
  type        = string

  validation {
    condition     = can(regex("^repo:[^:]+/[^:]+:environment:[A-Za-z0-9._-]+$", var.github_oidc_subject))
    error_message = "github_oidc_subject must be repo:<owner>/<repo>:environment:<name>."
  }
}

variable "alarm_email" {
  description = "Human-approved email receiver for monitor action group and budget alerts."
  type        = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.alarm_email))
    error_message = "alarm_email must be a valid email address."
  }
}

variable "monthly_budget_usd" {
  description = "Hard cost-guardrail budget amount in USD for the disposable lab."
  type        = number
  default     = 25

  validation {
    condition     = var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 100
    error_message = "monthly_budget_usd must be greater than 0 and no more than 100."
  }
}

variable "budget_start_date" {
  description = "First day of the approved budget month as an RFC3339 UTC timestamp."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{4}-[0-9]{2}-01T00:00:00Z$", var.budget_start_date))
    error_message = "budget_start_date must be the first day of a month at midnight UTC in RFC3339 format (YYYY-MM-01T00:00:00Z)."
  }
}

variable "log_retention_days" {
  description = "Azure Monitor Log Analytics and Application Insights retention in days."
  type        = number
  default     = 30

  validation {
    condition     = var.log_retention_days >= 30 && var.log_retention_days <= 90
    error_message = "log_retention_days must be between 30 and 90."
  }
}

variable "log_daily_quota_gb" {
  description = "Daily Log Analytics ingestion cap in GB."
  type        = number
  default     = 1

  validation {
    condition     = var.log_daily_quota_gb >= 1 && var.log_daily_quota_gb <= 5
    error_message = "log_daily_quota_gb must be between 1 and 5."
  }
}

variable "app_insights_daily_data_cap_gb" {
  description = "Daily Application Insights ingestion cap in GB."
  type        = number
  default     = 1

  validation {
    condition     = var.app_insights_daily_data_cap_gb >= 1 && var.app_insights_daily_data_cap_gb <= 5
    error_message = "app_insights_daily_data_cap_gb must be between 1 and 5."
  }
}

variable "blob_retention_days" {
  description = "Lifecycle deletion window for disposable Blob objects/versions/snapshots."
  type        = number
  default     = 30

  validation {
    condition     = var.blob_retention_days >= 7 && var.blob_retention_days <= 90
    error_message = "blob_retention_days must be between 7 and 90."
  }
}
