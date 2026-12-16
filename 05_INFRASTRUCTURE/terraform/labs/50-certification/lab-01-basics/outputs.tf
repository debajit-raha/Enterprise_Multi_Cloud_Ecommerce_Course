output "greeting" {
  description = "Normalized greeting produced by locals."
  value       = terraform_data.greeting.output.greeting
}

output "tags" {
  description = "Common lab tags map."
  value       = terraform_data.greeting.output.tags
}

output "summary" {
  description = "JSON-friendly summary output."
  value = {
    greeting = local.greeting
    env      = terraform_data.greeting.output.env
    service  = local.normalized_service
  }
}
