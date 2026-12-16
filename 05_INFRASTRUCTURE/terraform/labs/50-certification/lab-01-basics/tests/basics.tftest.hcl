run "default_plan_builds_greeting" {
  command = apply

  assert {
    condition     = output.greeting == "hello-catalog"
    error_message = "Default greeting must be hello-catalog."
  }
  assert {
    condition     = output.tags["iac-owner"] == "terraform"
    error_message = "Tag owner must be terraform."
  }
}

run "trimmed_service_is_normalized" {
  command = apply

  variables {
    environment = "lab"
    service     = "order"
  }

  assert {
    condition     = output.summary.service == "order" && output.summary.env == "lab"
    error_message = "Summary must use normalized service and supplied environment."
  }
}

run "reject_prod_environment" {
  command = plan

  variables {
    environment = "prod"
  }

  expect_failures = [var.environment]
}
