run "module_plan_composes_name" {
  command = apply

  assert {
    condition     = output.module_message == "ECOMMERCE-CATALOG-LAB"
    error_message = "Module must produce ECOMMERCE-CATALOG-LAB."
  }
}

run "reject_invalid_service" {
  command = plan

  variables {
    service = "BAD"
  }

  expect_failures = [var.service]
}
