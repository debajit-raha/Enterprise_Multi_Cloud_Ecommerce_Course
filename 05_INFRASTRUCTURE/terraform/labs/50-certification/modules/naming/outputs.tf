output "full_name" {
  description = "Uppercase project-service-environment identifier."
  value       = terraform_data.name.output
}
