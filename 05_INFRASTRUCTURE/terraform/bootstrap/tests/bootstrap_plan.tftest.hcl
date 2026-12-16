mock_provider "aws" {}

variables {
  aws_account_id = "111122223333"
  aws_region     = "us-east-1"
  expiry         = "persistent"
  owner          = "course-platform"
}

run "bootstrap_plan_defaults" {
  command = plan
  assert {
    condition     = output.backend_use_lockfile == true
    error_message = "Bootstrap must advertise S3 native lockfile use."
  }
  assert {
    condition     = output.state_bucket_name == "ecommerce-bootstrap-tfstate-111122223333"
    error_message = "State bucket name must be deterministic per account."
  }
  assert {
    condition     = output.backend_region == "us-east-1"
    error_message = "Backend region must match approved variable."
  }
}

run "reject_invalid_account_id" {
  command = plan
  variables {
    aws_account_id = "12345"
  }
  expect_failures = [var.aws_account_id]
}

run "reject_invalid_expiry" {
  command = plan
  variables {
    expiry = "tomorrow"
  }
  expect_failures = [var.expiry]
}
