output "secret_arns" { value = { for name, secret in aws_secretsmanager_secret.placeholder : name => secret.arn } }
output "secret_names" { value = { for name, secret in aws_secretsmanager_secret.placeholder : name => secret.name } }
output "secret_count" { value = length(aws_secretsmanager_secret.placeholder) }
