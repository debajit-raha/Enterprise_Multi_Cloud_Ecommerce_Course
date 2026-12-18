mock_provider "aws" {}

variables {
  aws_region = "us-east-1"
}

run "default_plan_keeps_ecs_primary_and_hashicorp_lab_bounded" {
  command = plan

  assert {
    condition     = output.packer_ami_id == "ami-0123456789abcdef0" && output.packer_scan_result == "PASS"
    error_message = "Packer image contract must use the approved immutable AMI and PASS scan result."
  }
  assert {
    condition     = output.packer_plugin_version == "= 1.8.4" && output.packer_fargate_build_allowed == false
    error_message = "Packer plugin must be pinned and Fargate image builds must remain disallowed."
  }
  assert {
    condition     = output.consul_server_count == 1 && output.consul_connect_enabled == false && output.consul_non_secret_kv_allowed == true
    error_message = "Default Consul lab must be cost-bounded, mesh optional/off and KV non-secret only."
  }
  assert {
    condition     = output.boundary_controller_count == 1 && output.boundary_worker_count == 1 && output.boundary_application_auth_replaced == false
    error_message = "Boundary lab must be bounded and never replace application authentication."
  }
  assert {
    condition     = output.boundary_credential_broker_mode == "vault-env-token-not-embedded"
    error_message = "Boundary credential brokering must reference Vault without embedding secret tokens."
  }
  assert {
    condition     = output.nomad_primary_runtime == "ecs-fargate" && output.nomad_comparison_only == true && output.nomad_server_count == 1 && output.nomad_client_count == 1
    error_message = "Nomad must remain comparison-only while ECS Fargate remains primary."
  }
  assert {
    condition     = output.common_tags["env"] == "aws-dev" && output.common_tags["iac-owner"] == "terraform-hashicorp-lab" && output.common_tags["data-class"] == "synthetic"
    error_message = "All modules must receive required common tags."
  }
}

run "consul_three_servers_and_optional_connect_stay_private" {
  command = plan
  variables {
    consul_server_count = 3
    enable_connect      = true
  }

  assert {
    condition     = output.consul_server_count == 3 && output.consul_connect_enabled == true
    error_message = "Approved Consul multi-server/Connect override must plan with bounded count and explicit flag."
  }
  assert {
    condition     = output.consul_mesh_mtls_mode == "consul-connect-auto-encrypt-verify-in-lab"
    error_message = "Consul Connect mode must remain a candidate requiring lab mTLS verification."
  }
}

run "reject_missing_pinned_packer_checksum" {
  command = plan
  variables {
    base_image_checksum = "not-a-sha256"
  }
  expect_failures = [var.base_image_checksum]
}

run "reject_packer_fargate_target" {
  command = plan
  variables {
    packer_target_workload = "fargate"
  }
  expect_failures = [var.packer_target_workload]
}

run "reject_unpinned_packer_plugin" {
  command = plan
  variables {
    packer_plugin_version = "~> 1.8.0"
  }
  expect_failures = [var.packer_plugin_version]
}

run "reject_public_world_cidr" {
  command = plan
  variables {
    allowed_cidr_blocks = ["0.0.0.0/0"]
  }
  expect_failures = [var.allowed_cidr_blocks]
}

run "reject_nomad_as_primary_runtime" {
  command = plan
  variables {
    nomad_primary_runtime = "nomad"
  }
  expect_failures = [var.nomad_primary_runtime]
}

run "reject_non_https_vault_addr" {
  command = plan
  variables {
    vault_addr = "http://vault.ecom.internal:8200"
  }
  expect_failures = [var.vault_addr]
}
