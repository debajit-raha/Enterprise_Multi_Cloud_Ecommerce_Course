run "default_message" {
  command = apply
  assert {
    condition     = output.message == "lab-dev"
    error_message = "Default message must be lab-dev."
  }
}

run "lab_environment_override" {
  command = apply
  variables {
    environment = "lab"
  }
  assert {
    condition     = output.message == "lab-lab"
    error_message = "Message must include supplied environment."
  }
}

run "reject_unknown_environment" {
  command = plan
  variables {
    environment = "prod"
  }
  expect_failures = [var.environment]
}
