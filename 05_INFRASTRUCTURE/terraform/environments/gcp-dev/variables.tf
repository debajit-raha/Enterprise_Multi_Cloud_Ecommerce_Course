variable "environment" {
  description = "Explicit disposable lab environment allowlist; only gcp-dev is accepted."
  type        = string
  default     = "gcp-dev"

  validation {
    condition     = var.environment == "gcp-dev"
    error_message = "Only the explicit disposable environment gcp-dev is allowed."
  }
}

variable "project_id" {
  description = "Human-approved Google Cloud project ID for the disposable lab."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "project_id must be a valid 6-30 character lowercase GCP project ID."
  }
}

variable "project_number" {
  description = "Numeric project number used in workload identity federation principal sets."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{6,20}$", var.project_number))
    error_message = "project_number must be a numeric GCP project number."
  }
}

variable "billing_account_id" {
  description = "Human-approved billing account ID used only for the monthly budget resource."
  type        = string

  validation {
    condition     = can(regex("^[0-9A-Fa-f]{6}-[0-9A-Fa-f]{6}-[0-9A-Fa-f]{6}$", var.billing_account_id))
    error_message = "billing_account_id must match the GCP billing account format XXXXXX-XXXXXX-XXXXXX."
  }
}

variable "region" {
  description = "Approved GCP region allowlist for the disposable portability slice."
  type        = string
  default     = "us-central1"

  validation {
    condition     = contains(["us-central1", "us-east1", "us-west1", "europe-west1", "europe-west4"], var.region)
    error_message = "region must be one of the approved lab regions."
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
  description = "Human owner label for the disposable lab."
  type        = string
  default     = "course-platform"

  validation {
    condition     = length(trimspace(var.owner)) >= 3
    error_message = "owner must identify a responsible owner."
  }
}

variable "project" {
  description = "Project label prefix."
  type        = string
  default     = "ecommerce-platform"

  validation {
    condition     = length(trimspace(var.project)) >= 3
    error_message = "project must contain at least 3 characters."
  }
}

variable "cost_center" {
  description = "Cost-center label used by the course budget guard."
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
  description = "Human-approved teardown date in YYYY-MM-DD format; approval must enforce a future date."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{4}-[0-9]{2}-[0-9]{2}$", var.expiry))
    error_message = "expiry must be a YYYY-MM-DD date approved for teardown."
  }
}

variable "vpc_cidr" {
  description = "Private /16 address space isolated from AWS 10.20.0.0/16, CDK 10.52.0.0/16 and Azure 10.53.0.0/16."
  type        = string
  default     = "10.54.0.0/16"

  validation {
    condition = (
      can(regex("^10\\.[0-9]{1,3}\\.[0-9]{1,3}\\.0/16$", var.vpc_cidr)) &&
      !contains(["10.20.0.0/16", "10.52.0.0/16", "10.53.0.0/16"], var.vpc_cidr)
    )
    error_message = "vpc_cidr must be a private 10.x /16 network distinct from the AWS, CDK and Azure tracks."
  }
}

variable "sql_tier" {
  description = "Cost-guarded Cloud SQL shared-core lab tier."
  type        = string
  default     = "db-f1-micro"

  validation {
    condition     = contains(["db-f1-micro", "db-g1-small"], var.sql_tier)
    error_message = "sql_tier must be an approved shared-core lab tier."
  }
}

variable "sql_database_version" {
  description = "Supported PostgreSQL major version for Cloud SQL."
  type        = string
  default     = "POSTGRES_16"

  validation {
    condition     = contains(["POSTGRES_15", "POSTGRES_16", "POSTGRES_17"], var.sql_database_version)
    error_message = "sql_database_version must be POSTGRES_15, POSTGRES_16 or POSTGRES_17."
  }
}

variable "sql_disk_size_gb" {
  description = "Cost-guarded Cloud SQL disk size in GB."
  type        = number
  default     = 10

  validation {
    condition     = var.sql_disk_size_gb >= 10 && var.sql_disk_size_gb <= 128
    error_message = "sql_disk_size_gb must be between 10 and 128 GB for the lab."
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

variable "sql_admin_iam_email" {
  description = "Human-approved Google Workspace/Cloud Identity principal email for Cloud SQL IAM admin user."
  type        = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.sql_admin_iam_email))
    error_message = "sql_admin_iam_email must be a valid principal email address."
  }
}

variable "github_repository" {
  description = "Restricted GitHub repository owner/name allowed to federate into GCP workload identity."
  type        = string

  validation {
    condition     = can(regex("^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", var.github_repository))
    error_message = "github_repository must be owner/repository without scheme or extra path."
  }
}

variable "github_environment" {
  description = "Restricted GitHub Actions environment allowed by the OIDC attribute condition."
  type        = string
  default     = "gcp-dev"

  validation {
    condition     = can(regex("^[A-Za-z0-9._-]+$", var.github_environment))
    error_message = "github_environment must contain only letters, digits, dot, underscore or hyphen."
  }
}

variable "alarm_email" {
  description = "Human-approved email receiver for Cloud Monitoring alerts and budget notifications."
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

variable "blob_retention_days" {
  description = "Lifecycle deletion age for disposable GCS objects/versions."
  type        = number
  default     = 30

  validation {
    condition     = var.blob_retention_days >= 7 && var.blob_retention_days <= 90
    error_message = "blob_retention_days must be between 7 and 90."
  }
}

variable "ack_deadline_seconds" {
  description = "Bounded Pub/Sub subscription acknowledgement deadline in seconds."
  type        = number
  default     = 30

  validation {
    condition     = var.ack_deadline_seconds >= 10 && var.ack_deadline_seconds <= 600
    error_message = "ack_deadline_seconds must be between 10 and 600."
  }
}

variable "max_delivery_attempts" {
  description = "Bounded Pub/Sub dead-letter maximum delivery attempts."
  type        = number
  default     = 5

  validation {
    condition     = var.max_delivery_attempts >= 5 && var.max_delivery_attempts <= 10
    error_message = "max_delivery_attempts must be between 5 and 10."
  }
}
