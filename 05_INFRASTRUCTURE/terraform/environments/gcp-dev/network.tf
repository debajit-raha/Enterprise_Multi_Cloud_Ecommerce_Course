resource "google_project_service" "required" {
  for_each = local.required_services

  project = var.project_id
  service = each.value

  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_compute_network" "this" {
  name                            = "vpc-${local.name_prefix}"
  project                         = var.project_id
  auto_create_subnetworks         = false
  routing_mode                    = "REGIONAL"
  delete_default_routes_on_create = true
  description                     = "Isolated 10.54.0.0/16 VPC for the disposable GCP portability slice."
}

resource "google_compute_subnetwork" "services" {
  name                     = "snet-${local.name_prefix}-services"
  project                  = var.project_id
  region                   = var.region
  network                  = google_compute_network.this.id
  ip_cidr_range            = local.subnet_prefixes.services
  private_ip_google_access = true
  description              = "Private services subnet with no public IP allocation; no NAT gateway is provisioned."

  log_config {
    aggregation_interval = "INTERVAL_5_SEC"
    flow_sampling        = 0.5
    metadata             = "INCLUDE_ALL_METADATA"
  }

  depends_on = [google_project_service.required]
}

resource "google_compute_global_address" "private_services" {
  name          = "psa-${local.name_prefix}"
  project       = var.project_id
  purpose       = "VPC_PEERING"
  address_type  = "INTERNAL"
  network       = google_compute_network.this.id
  address       = cidrhost(local.subnet_prefixes.private_services, 0)
  prefix_length = 24
  description   = "Reserved range for private service access from the isolated VPC to managed services."

  depends_on = [google_project_service.required]
}

resource "google_service_networking_connection" "private_vpc_connection" {
  network                 = google_compute_network.this.id
  service                 = "servicenetworking.googleapis.com"
  reserved_peering_ranges = [google_compute_global_address.private_services.name]

  depends_on = [
    google_project_service.required,
    google_compute_global_address.private_services,
  ]
}

resource "google_compute_firewall" "allow_private_services" {
  name        = "fw-${local.name_prefix}-allow-private-services"
  project     = var.project_id
  network     = google_compute_network.this.name
  direction   = "INGRESS"
  priority    = 1000
  description = "Allow only the private services subnet to reach tagged internal workloads on PostgreSQL and TLS ports."

  source_ranges = [local.subnet_prefixes.services]
  target_tags   = ["gcp-portability-services"]

  allow {
    protocol = "tcp"
    ports    = ["5432", "443"]
  }

  log_config {
    metadata = "INCLUDE_ALL_METADATA"
  }

  depends_on = [google_project_service.required]
}

resource "google_compute_firewall" "deny_internet_ingress" {
  name        = "fw-${local.name_prefix}-deny-internet-ingress"
  project     = var.project_id
  network     = google_compute_network.this.name
  direction   = "INGRESS"
  priority    = 4000
  description = "Explicitly deny all internet ingress; no public listener, public IP or ingress edge is provisioned in this slice."

  source_ranges = ["0.0.0.0/0"]

  deny {
    protocol = "all"
  }

  log_config {
    metadata = "INCLUDE_ALL_METADATA"
  }

  depends_on = [google_project_service.required]
}
